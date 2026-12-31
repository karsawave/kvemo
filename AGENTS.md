# AGENTS.md

This repo is one Agent Skill, `skills/kvemo/`, and one subagent, `agents/kvemo-historian.md`. kwav uses them for `/kwav history`.

- This skill must work on its own and when any agent or skill calls it. kwav is one caller, never a requirement: do not make a step depend on kwav being installed, on its files, or on another skill. Anything from another skill is optional input with a fallback, and the subagent talks about "the caller", not kwav.
- Everything in the skill is English. Docs come in pairs: `README.md` (English) and `README.id.md` (Indonesian).
- `scripts/history.py` parses the format in kwav's `skills/kwav/templates/report.md`, in both languages, and the smaller "Report format" in `SKILL.md` that any tool can write. If either format, a module prefix, or a section label changes, change the script and its tests too.
- Keep it read-only, local, and standard library only. It never prints evidence from a report.
- If the summary format changes, check "History delegation" in kwav's `SKILL.md`.
- Run `python test/test_history.py` after every change.
- No em dash, en dash, ellipsis character, or curly quotes anywhere (CI fails on them).
- User-visible changes go under `## Unreleased` in `CHANGELOG.md`. Keep the version in `SKILL.md` and `.claude-plugin/plugin.json` the same.

## Code style

Write code that a programmer who has never seen this repo can follow.

- English for everything in code: names of files, functions, variables, and tests, plus comments, docstrings, log lines, and commit messages. Text shown to the user, and the content of a skill, may be Indonesian. Keep that text apart from the logic.
- Names say what a thing is or does: `parse_report`, not `proc` or `data2`. Follow the language's convention (PEP 8 for Python, camelCase for JavaScript).
- One function, one job. Return early instead of nesting deeply. Give a number or string with a special meaning a named constant.
- Comments explain why, not what. Delete dead code instead of commenting it out.
- Use the standard library and helpers that already exist before adding a dependency or an abstraction. Pin the dependencies you do add.
- Validate input from users, files, and the network. Error messages say what went wrong and what to do. Never swallow an error silently.
- No secrets in code, logs, or tests. Never build a shell command or SQL query by joining strings with input.
- Logic that can break gets a test. Run the tests before every commit.
- Older code that is still in Indonesian: do not mix languages in one file. Translate the whole file in its own commit, with no change in behavior, before adding to it. Command flags, config keys, file formats, and status words that users or other skills rely on keep their names, unless the old name keeps working as an alias.

## Releases

Only when asked.

1. Bump the version in `skills/kvemo/SKILL.md`, `.claude-plugin/plugin.json`, and the placeholder in `.github/ISSUE_TEMPLATE/bug_report.yml`.
2. Rename `## Unreleased` in `CHANGELOG.md` to `## kvemo (Karsa Wave Memory) X.Y.Z · YYYY-MM-DD`.
3. Commit `Release X.Y.Z`, tag `vX.Y.Z`, push both. The `release` workflow checks the versions, builds `kvemo.skill`, and publishes the release with that CHANGELOG section as notes.
