# Changelog

## kvemo (Karsa Wave Memory) 0.1.0 · 2026-12-28
- First version: `kvemo` skill, read-only `kvemo-historian` subagent, and `history.py`, which builds the history of kwav findings from saved reports (open, regressed, fixed, not seen, accepted)
- Warns when a finding, fixed, or accepted line in a report cannot be read
- CI checks every push, and once a week, that the sample report in kwav is still readable
