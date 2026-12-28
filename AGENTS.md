# AGENTS.md

This repo is one Agent Skill, `skills/kvemo/`, and one subagent, `agents/kvemo-historian.md`. kwav uses them for `/kwav history`.

- Everything in the skill is English. Docs come in pairs: `README.md` (English) and `README.id.md` (Indonesian).
- `scripts/history.py` parses the format in kwav's `skills/kwav/templates/report.md`, in both languages. If that format, a module prefix, or a section label changes, change the script and its tests too.
- Keep it read-only, local, and standard library only. It never prints evidence from a report.
- If the summary format changes, check "History delegation" in kwav's `SKILL.md`.
- Run `python test/test_history.py` after every change.
- No em dash, en dash, ellipsis character, or curly quotes anywhere (CI fails on them).
- User-visible changes go under `## Unreleased` in `CHANGELOG.md`. Keep the version in `SKILL.md` and `.claude-plugin/plugin.json` the same.

## Releases

Only when asked.

1. Bump the version in `skills/kvemo/SKILL.md` and `.claude-plugin/plugin.json`.
2. Rename `## Unreleased` in `CHANGELOG.md` to `## kvemo (Karsa Wave Memory) X.Y.Z · YYYY-MM-DD`.
3. Commit `Release X.Y.Z`, tag `vX.Y.Z`, push both. The `release` workflow checks the versions, builds `kvemo.skill`, and publishes the release with that CHANGELOG section as notes.
