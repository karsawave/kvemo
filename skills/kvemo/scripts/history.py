"""History of audit findings, built from the reports a project already has.

Usage: python -I history.py [project] [--find TEXT | --all] [--reports DIR] [--today YYYY-MM-DD]

Read-only, standard library only, no network. Prints IDs, paths, titles, and
report names. Never prints evidence, because evidence can contain secrets.

Reads kwav reports, and reports of any other tool that follow "Report format" in SKILL.md.
"""
import argparse
import datetime
import json
import re
import sys
from pathlib import Path

MODULES = {
    "SYS": "system", "SEC": "security", "PERF": "performance", "CODE": "code",
    "TEST": "test", "DB": "db", "UI": "ui", "SEO": "seo", "INFRA": "infra",
    "SDLC": "sdlc", "PRIV": "privacy", "DOCS": "docs",
}
SEVERITY = ["CRITICAL", "HIGH", "MEDIUM", "LOW"]
SECTIONS = {
    "findings": "findings", "temuan": "findings",
    "fixed since last report": "fixed", "diperbaiki sejak laporan terakhir": "fixed",
    "fixed": "fixed", "diperbaiki": "fixed",
    "accepted": "accepted", "diterima": "accepted",
    "not checked": "other", "tidak dicek": "other",
    "fix order": "other", "urutan perbaikan": "other",
}
ID = r"[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)*-(?:\d+|[A-Z]\d*)"
IDS = rf"({ID}(?:,\s*{ID})*)"
DATE = r"\d{4}-\d{2}-\d{2}"
# "all-2026-10-01-2.md" or "2026-10-01-scan.md"
NAME = re.compile(rf"(\w[\w.-]*?)-({DATE})(?:-(\d+))?\.md")
DATE_FIRST_NAME = re.compile(rf"({DATE})-(\w[\w.-]*)\.md")
KWAV = "kwav"
KWAV_REPORTS = {"all", *MODULES.values()}
DEFAULT_FOLDERS = ("docs/kwav", "docs/audit", "docs/audits")
FINDING = re.compile(rf"\W*\[({'|'.join(SEVERITY)})\]\s+{IDS}\s+(.+)")
LOCATION = re.compile(r"\W*(?:Location|Lokasi):\**\s*(.+)")
LIMIT = 10
SOON_DAYS = 30


def clean_path(text):
    """'./app\\a.php:13' and 'README.md (missing)' become 'app/a.php' and 'README.md'."""
    text = text.replace("`", "").strip()
    m = re.match(r"(.+?):\d+", text)
    text = m.group(1) if m else re.sub(r"\s*\([^()]*\)$", "", text) or text
    text = text.replace("\\", "/")
    return text[2:] if text.startswith("./") else text


def visible_lines(text):
    """Lines outside evidence: not indented and not in a code block."""
    lines = text.lstrip("\ufeff\n\r ").splitlines()
    if lines and lines[0].startswith("```"):
        lines = lines[1:]
    fenced = False
    for line in lines:
        if line.startswith("```"):
            fenced = not fenced
        elif not fenced and not line.startswith(("    ", "\t")):
            yield "".join(c for c in line if c.isprintable()).strip()


def split_name(filename):
    """Return (report name, date, number), or None when the file is not a dated report."""
    m = NAME.fullmatch(filename)
    if m:
        return m.group(1), m.group(2), int(m.group(3) or 1)
    m = DATE_FIRST_NAME.fullmatch(filename)
    return (m.group(2), m.group(1), 1) if m else None


def parse_report(path):
    module, date, number = split_name(path.name)
    source = KWAV if module in KWAV_REPORTS else module
    report = {"name": path.name, "module": module, "source": source, "date": date, "number": number,
              "diff": False, "skipped": set(), "seen": {}, "fixed": {}, "accepted": {}, "unread": 0, "unread_lines": 0}
    section, pending = "findings", None
    for line in visible_lines(path.read_text(encoding="utf-8", errors="replace")):
        section = SECTIONS.get(line.strip("#* :").lower(), section)
        if re.search(r"\bMode:\s*diff\b", line):
            report["diff"] = True
        if re.match(r"(Skipped modules|Modul dilewati):", line):
            # "seo: reason. infra: reason" and "test, infra, docs: one reason"
            names = "|".join(MODULES.values())
            for group in re.findall(rf"(?:^|[.;·,])\s*((?:{names})(?:(?:\s*,\s*|\s+(?:and|dan)\s+)(?:{names}))*)\s*:",
                                    line.split(":", 1)[1]):
                report["skipped"] |= set(re.findall(names, group))
        m = re.match(r"\|\s*(\w+)\s*\|\s*⚪", line)
        if m:
            report["skipped"].add(m.group(1))

        if section == "findings":
            m = FINDING.match(line)
            loc = LOCATION.match(line)
            if m:
                report["unread"] += pending is not None
                title = m.group(3).split("**")[0].strip()
                pending = (re.split(r",\s*", m.group(2)), m.group(1), title)
            elif re.match(rf"\W*\[({'|'.join(SEVERITY)})\]", line):
                report["unread"] += 1
            elif loc and pending:
                ids, severity, title = pending
                for i in ids:
                    report["seen"][(i, clean_path(loc.group(1)))] = (severity, title)
                pending = None
        elif section == "fixed":
            m = re.match(rf"[^\w(]*{IDS}\s+(.+)\s\(([^()]+(?:\([^()]*\))?)\)\s*$", line)
            if m:
                for i in re.split(r",\s*", m.group(1)):
                    report["fixed"][(i, clean_path(m.group(3)))] = m.group(2)
            elif re.match(rf"\W*{ID}\b", line):
                report["unread_lines"] += 1
        elif section == "accepted":
            m = re.match(rf"\W*{IDS}\s+(.+?):(?:\d+:)?\s", line)
            if m:
                for i in re.split(r",\s*", m.group(1)):
                    report["accepted"][(i, clean_path(m.group(2)))] = ""
            elif re.match(rf"\W*{ID}\b", line):
                report["unread_lines"] += 1
    report["unread"] += pending is not None
    return report


def read_reports(folder):
    """Every report in the folder, oldest first.

    A source other than kwav counts only if one of its files has finding lines,
    so dated notes in the same folder are left out.
    """
    if not folder.is_dir():
        return []
    reports = [parse_report(p) for p in folder.glob("*.md") if split_name(p.name)]
    sources = {r["source"] for r in reports if r["seen"] or r["fixed"] or r["accepted"] or r["unread"]}
    return sorted((r for r in reports if r["source"] in sources | {KWAV}),
                  key=lambda r: (r["date"], r["number"], r["name"]))


def covers(report, finding_id):
    """Whether a finding from the same source would be in this report if it still existed."""
    if report["diff"]:
        return False
    if report["source"] != KWAV:
        return True
    module = MODULES.get(finding_id.split("-")[0])
    return module is not None and report["module"] in ("all", module) and module not in report["skipped"]


def build(reports):
    """One entry per ID + path + source, with its events in report order."""
    entries = {}
    for r in reports:
        for event in ("fixed", "accepted", "seen"):
            for key, value in r[event].items():
                e = entries.setdefault((*key, r["source"]), {"severity": "", "title": "", "events": []})
                if event == "seen":
                    e["severity"], e["title"] = value
                e["title"] = e["title"] or value
                e["events"].append((event, r))
        for key, e in entries.items():
            if key[2] == r["source"] and e["events"][-1][1] is not r and e["events"][-1][0] == "seen" and covers(r, key[0]):
                e["events"].append(("missing", r))
    for e in entries.values():
        names = [name for name, _ in e["events"]]
        e["status"] = {"seen": "open", "missing": "not seen"}.get(names[-1], names[-1])
        last_fix = max((i for i, n in enumerate(names) if n == "fixed"), default=-1)
        if e["status"] == "open" and last_fix >= 0:
            e["status"] = "regressed"
        run = [r for n, r in e["events"][last_fix + 1:] if n == "seen"]
        e["since"] = run[0]["date"] if run else e["events"][0][1]["date"]
        e["times"] = len(run)
    return entries


def merge(entries):
    """IDs that share one finding (same file, title, and history) become one entry."""
    groups = {}
    for (finding_id, path, source), e in entries.items():
        history = tuple((name, r["name"]) for name, r in e["events"])
        groups.setdefault((path, source, e["title"] or finding_id, history), []).append((finding_id, e))
    return {(", ".join(i for i, _ in g), path, source): g[0][1] for (path, source, _, _), g in groups.items()}


def load_config(root):
    path = root / ".kwav.json"
    if not path.is_file():
        return {}, None
    try:
        config = json.loads(path.read_text(encoding="utf-8-sig"))
    except (ValueError, OSError) as error:
        return {}, f".kwav.json could not be read ({type(error).__name__}), defaults used"
    return (config, None) if isinstance(config, dict) else ({}, ".kwav.json is not an object, defaults used")


def acceptance_dates(config, today):
    accept = config.get("accept", config.get("terima"))
    for a in accept if isinstance(accept, list) else []:
        if not isinstance(a, dict) or not a.get("reason") or not a.get("until"):
            continue
        label = f"{a.get('id')} {a.get('path') or '(every file)'}"
        try:
            until = datetime.date.fromisoformat(str(a["until"]))
        except ValueError:
            yield f"{label}: invalid date {a['until']}"
            continue
        if until < today:
            yield f"{label}: expired {until}"
        elif (until - today).days <= SOON_DAYS:
            yield f"{label}: expires {until}"


def describe(key, e):
    severity = f"[{e['severity']}] " if e["severity"] else ""
    source = "" if key[2] == KWAV else f" [{key[2]}]"
    return f"{severity}{key[0]} {key[1]}: {e['title'] or '(no title)'}{source}"


def block(title, lines, limit):
    print(f"\n{title}: {len(lines) or 'none'}")
    for line in lines[:limit]:
        print(f"- {line}")
    if len(lines) > limit:
        print(f"- {len(lines) - limit} more, use --all")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="History of audit findings.")
    ap.add_argument("project", nargs="?", default=".")
    ap.add_argument("--find", help="finding ID (exact) or part of a path")
    ap.add_argument("--all", action="store_true", help="full lists, including fixed and accepted findings")
    ap.add_argument("--reports", help="report folder, default from .kwav.json, else the first of "
                    + ", ".join(DEFAULT_FOLDERS) + " with reports")
    ap.add_argument("--today", type=datetime.date.fromisoformat, default=datetime.date.today())
    args = ap.parse_args()

    root = Path(args.project)
    config, warning = load_config(root)
    chosen = args.reports or config.get("reports") or config.get("laporan")
    folders = [root / str(name) for name in ([chosen] if chosen else DEFAULT_FOLDERS)]
    folder, reports = next(((f, found) for f in folders if (found := read_reports(f))), (None, []))
    if warning:
        print(f"Warning: {warning}")
    if not reports:
        print("No audit reports in " + ", ".join(f.as_posix() for f in folders))
        return 1

    entries = build(reports)
    print(f"Reports: {len(reports)} ({reports[0]['name']} to {reports[-1]['name']}) in {folder.as_posix()}")
    for r in reports:
        if r["unread"]:
            print(f"Warning: {r['name']}: {r['unread']} finding(s) without a readable ID or location, left out")
        if r["unread_lines"]:
            print(f"Warning: {r['name']}: {r['unread_lines']} fixed or accepted line(s) without a readable path, "
                  "left out, so a returning finding may show as open")

    if args.find:
        text = args.find.replace("\\", "/").lower()
        exact_id = re.fullmatch(ID, args.find.upper())
        hits = {k: e for k, e in entries.items()
                if (k[0].lower() == text if exact_id else text in k[1].lower())}
        print(f"Matches for {args.find}: {len(hits) or 'none'}")
        for key, e in sorted(hits.items()):
            print(f"\n{describe(key, e)}\nStatus: {e['status']}")
            for event, r in e["events"]:
                print(f"- {r['date']} {event} ({r['name']})")
        return 0

    by_status = {s: [] for s in ("open", "regressed", "fixed", "not seen", "accepted")}
    for item in merge(entries).items():
        by_status[item[1]["status"]].append(item)
    print("Findings: " + ", ".join(f"{len(v)} {s}" for s, v in by_status.items()))

    limit = len(entries) if args.all else LIMIT

    def order(item):
        return (SEVERITY + [""]).index(item[1]["severity"]), item[1]["since"], item[0]

    block("Regressed", [f"{describe(k, e)} (back since {e['since']})"
                        for k, e in sorted(by_status["regressed"], key=order)], limit)
    block("Open, by severity then age", [f"{describe(k, e)} (since {e['since']}, in {e['times']} report(s))"
                                         for k, e in sorted(by_status["open"], key=order)], limit)
    block("Not seen in a later full report, never listed as fixed",
          [describe(k, e) for k, e in sorted(by_status["not seen"], key=order)], limit)
    if args.all:
        for status in ("fixed", "accepted"):
            block(status.capitalize(), [f"{describe(k, e)} ({e['events'][-1][1]['name']})"
                                        for k, e in sorted(by_status[status], key=order)], limit)
    block("Acceptance expired or ending within 30 days", list(acceptance_dates(config, args.today)), LIMIT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
