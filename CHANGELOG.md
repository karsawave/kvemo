# Changelog

## Unreleased
- README: "Related skills" lists kvarti, for articles

## kvemo (Karsa Wave Memory) 0.2.1 · 2026-12-31
- The `kvemo-historian` description puts any caller first, with kwav as an example
- README: "Related skills" lists the other skills of the family, and a new "Contributing" section
- Issue forms for wrong results and ideas

## kvemo (Karsa Wave Memory) 0.2.0 · 2026-12-31
- Works without kwav: reads reports of any tool that follows the "Report format" in `SKILL.md`, with any ID prefix
- Each tool has its own history, so a report of one tool never changes the status of another tool's findings
- Without a configured folder, also looks in `docs/audit` and `docs/audits`

## kvemo (Karsa Wave Memory) 0.1.0 · 2026-12-28
- First version: `kvemo` skill, read-only `kvemo-historian` subagent, and `history.py`, which builds the history of kwav findings from saved reports (open, regressed, fixed, not seen, accepted)
- Warns when a finding, fixed, or accepted line in a report cannot be read
- CI checks every push, and once a week, that the sample report in kwav is still readable
