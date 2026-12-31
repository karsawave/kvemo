"""Runs history.py on small report sequences. Usage: python test/test_history.py"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "skills/kvemo/scripts/history.py"
SECRET = "sk_live_do_not_print"


def finding(ids, path, severity="HIGH", title="Some title", label="Location"):
    return (f"**🟠 [{severity}] {ids} {title}** [new]\nModule: security\n{label}: {path}\n"
            f"Evidence:\n    key = '{SECRET}'\n    **🔴 [CRITICAL] SEC-99 fake**\n    Location: fake.php:1\nImpact: x\n")


def report(*findings, mode="full", fixed=(), accepted=(), skipped=""):
    text = f"kwav · Karsa Wave Audit · all · demo\nkwav version: 1.4.1 · Date: x · Mode: {mode}\n"
    if skipped:
        text += f"Skipped modules: {skipped}\n"
    text += "\n" + "\n".join(findings)
    if fixed:
        text += "\nFixed since last report\n" + "\n".join(f"✅ {f}" for f in fixed) + "\n"
    if accepted:
        text += "\nAccepted\n" + "\n".join(f"- {a}" for a in accepted) + "\n"
    return text + "\nNot checked\n⚪ SEC-19 HTTPS: no server config.\n\nFix order\n1. SEC-2 Some title\n"


class HistoryTest(unittest.TestCase):
    def run_history(self, files, *args, config=None, folder="docs/kwav", code=0):
        with tempfile.TemporaryDirectory() as tmp:
            reports = Path(tmp) / folder
            reports.mkdir(parents=True)
            for name, text in files.items():
                (reports / name).write_text(text, encoding="utf-8")
            if config is not None:
                (Path(tmp) / ".kwav.json").write_text(config, encoding="utf-8")
            done = subprocess.run([sys.executable, "-I", str(SCRIPT), tmp, "--today", "2026-12-28", *args],
                                  capture_output=True, encoding="utf-8")
        self.assertEqual(done.returncode, code, done.stderr)
        self.assertNotIn(SECRET, done.stdout)
        self.assertNotIn("SEC-99", done.stdout)
        return done.stdout

    def test_open_age_survives_line_move_and_diff_report(self):
        out = self.run_history({
            "all-2026-10-01.md": report(finding("SEC-2", "a.php:3")),
            "all-2026-10-02.md": report(finding("DB-3", "b.php:9"), mode="diff"),
            "all-2026-10-03.md": report(finding("SEC-2", "./a.php:8"), finding("DB-3", "b.php:9")),
        })
        self.assertIn("2 open, 0 regressed, 0 fixed, 0 not seen", out)
        self.assertIn("SEC-2 a.php: Some title (since 2026-10-01, in 2 report(s))", out)

    def test_regressed_only_after_listed_as_fixed(self):
        out = self.run_history({
            "all-2026-10-01.md": report(finding("SEC-2", "a.php:3"), finding("UI-1", "c.php:1")),
            "all-2026-10-02.md": report(fixed=["SEC-2 Some title (a.php)"]),
            "all-2026-10-03.md": report(finding("SEC-2", "a.php:3"), finding("UI-1", "c.php:1")),
        })
        self.assertIn("1 open, 1 regressed", out)
        self.assertIn("SEC-2 a.php: Some title (back since 2026-10-03)", out)

    def test_missing_is_not_called_fixed(self):
        out = self.run_history({
            "all-2026-10-01.md": report(finding("SEC-2", "a.php:3"), finding("SEO-1", "d.php:1")),
            "all-2026-10-02.md": report(skipped="seo: every page is behind login."),
        })
        self.assertIn("1 open, 0 regressed, 0 fixed, 1 not seen", out)

    def test_skipped_modules_sharing_one_reason(self):
        out = self.run_history({
            "all-2026-10-01.md": report(finding("TEST-1", "tests/ (missing)"), finding("DOCS-1", "README.md (missing)"),
                                        finding("DB-3", "a.php:3")),
            "all-2026-10-02.md": report(skipped="test, infra, docs: no related db file · seo: behind login"),
        })
        self.assertIn("2 open, 0 regressed, 0 fixed, 1 not seen", out)

    def test_other_module_report_says_nothing(self):
        out = self.run_history({
            "all-2026-10-01.md": report(finding("DB-3", "a.php:3")),
            "security-2026-10-02.md": report(),
        })
        self.assertIn("1 open", out)

    def test_same_day_numbers_sort_as_numbers(self):
        files = {f"all-2026-10-01-{n}.md": report() for n in range(2, 10)}
        files["all-2026-10-01.md"] = report()
        files["all-2026-10-01-10.md"] = report(finding("SEC-2", "a.php:3"))
        self.assertIn("1 open", self.run_history(files))

    def test_indonesian_merged_missing_and_accepted(self):
        text = (report(finding("SEC-27, SEC-42", "config.php:4", label="Lokasi"),
                       finding("DOCS-1", "README.md (missing)", label="Lokasi"), mode="penuh")
                + "\nDiterima\n- SEC-13 invoice.php: disengaja (sampai 2027-01-10)\n")
        out = self.run_history({"all-2026-10-01.md": text})
        self.assertIn("2 open", out)
        self.assertIn("SEC-27, SEC-42 config.php: Some title", out)
        self.assertIn("1 accepted", out)
        self.assertIn("DOCS-1 README.md:", out)

    def test_merged_ids_split_when_only_one_is_fixed(self):
        out = self.run_history({
            "all-2026-10-01.md": report(finding("SEC-35, DB-4", "a.php:3")),
            "all-2026-10-02.md": report(finding("DB-4", "a.php:3"), fixed=["SEC-35 Some title (a.php)"]),
        })
        self.assertIn("1 open, 0 regressed, 1 fixed", out)

    def test_find(self):
        files = {"all-2026-10-01.md": report(finding("SEC-2", "app/a.php:3"), finding("SEC-25", "b.php:1"))}
        out = self.run_history(files, "--find", "sec-2")
        self.assertIn("Matches for sec-2: 1", out)
        self.assertIn("- 2026-10-01 seen (all-2026-10-01.md)", out)
        self.assertIn("Matches for app\\a: 1", self.run_history(files, "--find", "app\\a"))

    def test_all_lists_everything(self):
        files = {"all-2026-10-01.md": report(*[finding("SEC-2", f"f{n}.php:1") for n in range(12)],
                                             fixed=["SEC-4 Old (z.php)"], accepted=["SEC-5 y.php: reason"])}
        self.assertIn("2 more, use --all", self.run_history(files))
        out = self.run_history(files, "--all")
        self.assertNotIn("more, use", out)
        self.assertIn("SEC-4 z.php: Old (all-2026-10-01.md)", out)
        self.assertIn("SEC-5 y.php: (no title)", out)

    def test_unreadable_fixed_and_accepted_lines_are_reported(self):
        good = {"all-2026-10-01.md": report(fixed=["SEC-2 Old (a.php)"], accepted=["SEC-5 y.php: reason"])}
        self.assertNotIn("Warning", self.run_history(good))
        bad = {"all-2026-10-01.md": report(fixed=["SEC-2 Old, no path"], accepted=["SEC-5 no colon"])}
        self.assertIn("2 fixed or accepted line(s) without a readable path", self.run_history(bad))

    def test_config(self):
        config = ('{"laporan": "audit", "terima": ['
                  '{"id": "SEC-1", "reason": "x", "until": "2026-12-01"},'
                  '{"id": "SEC-2", "path": "a.php", "reason": "x", "until": "2027-01-10"},'
                  '{"id": "SEC-3", "reason": "x", "until": "2027-12-01"}]}')
        out = self.run_history({"all-2026-10-01.md": report()}, config=config, folder="audit")
        self.assertIn("SEC-1 (every file): expired 2026-12-01", out)
        self.assertIn("SEC-2 a.php: expires 2027-01-10", out)
        self.assertNotIn("SEC-3", out)

    def test_unreadable_input_is_reported(self):
        old = "**🟠 [HIGH] No ID in kwav 1.0**\nLocation: a.php:1\n"
        out = self.run_history({"all-2026-10-01.md": old, "notes.md": "x"}, config="{broken")
        self.assertIn("1 finding(s) without a readable ID", out)
        self.assertIn(".kwav.json could not be read", out)
        self.assertIn("No audit reports", self.run_history({}, code=1))

    def test_other_tool_without_kwav(self):
        first = ("# Scan\n\n## Findings\n\n### [HIGH] AUTH-7 Weak token\n- **Location:** `src/auth.py:4`\n\n"
                 "### [LOW] CVE-2024-1234 Old library\nLocation: package.json\n")
        files = {"2026-10-01-scan.md": first,
                 "2026-10-02-scan.md": "## Fixed\n- AUTH-7 Weak token (src/auth.py)\n",
                 "2026-10-03-scan.md": "## Findings\n### [HIGH] AUTH-7 Weak token\nLocation: src/auth.py:9\n"}
        out = self.run_history(files, folder="docs/audit")
        self.assertIn("0 open, 1 regressed, 0 fixed, 1 not seen", out)
        self.assertIn("AUTH-7 src/auth.py: Weak token [scan] (back since 2026-10-03)", out)
        self.assertIn("Matches for cve-2024-1234: 1", self.run_history(files, "--find", "cve-2024-1234", folder="docs/audit"))
        self.assertIn("1 regressed", self.run_history(files, "--reports", "out", folder="out"))

    def test_clean_report_of_other_tool_closes_nothing_as_fixed(self):
        out = self.run_history({"scan-2026-10-01.md": finding("SEC-2", "a.php:3"), "scan-2026-10-02.md": "All good.\n"})
        self.assertIn("0 open, 0 regressed, 0 fixed, 1 not seen", out)

    def test_sources_do_not_affect_each_other(self):
        out = self.run_history({
            "scan-2026-10-01.md": finding("SEC-2", "a.php:3"),
            "all-2026-10-02.md": report(fixed=["SEC-2 Some title (a.php)"]),
            "notes-2026-10-03.md": "Meeting notes\n",
        })
        self.assertIn("Reports: 2 ", out)
        self.assertIn("1 open, 0 regressed, 1 fixed, 0 not seen", out)


if __name__ == "__main__":
    unittest.main()
