# kvemo

[![check](https://github.com/karsawave/kvemo/actions/workflows/check.yml/badge.svg)](https://github.com/karsawave/kvemo/actions/workflows/check.yml)
[![release](https://img.shields.io/github/v/release/karsawave/kvemo)](https://github.com/karsawave/kvemo/releases)
[![license: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

**English** · [Bahasa Indonesia](README.id.md)

kvemo (Karsa Wave Memory) is the memory of code audits. It reads the audit reports already saved in your project, from [kwav](https://github.com/karsawave/kwav) or any other tool, and shows which findings are open and since when, which were fixed, which came back, and which accepted risks expire soon.

It is read-only and local: no database, no embeddings, no network. The reports in your repo are the storage.

## What it looks like

```
Reports: 4, all-2026-10-01.md to all-2026-12-20.md
Open 6 · Regressed 1 · Fixed 5 · Not seen 1 · Accepted 1

Regressed
- [CRITICAL] SEC-13 invoice.php: IDOR on invoice endpoint, back since 2026-12-20
Open (most severe, then oldest)
- [HIGH] SEC-17 profile.php: Email change form has no CSRF token, since 2026-10-01
Next step: fix SEC-13 again and add a test for it.
```

## Install

Claude Code, with the `kvemo-historian` subagent:

```
/plugin marketplace add karsawave/kvemo
/plugin install kvemo@kvemo
```

From a clone, or for another agent, copy `skills/kvemo` into the folder your agent reads (`~/.claude/skills/`, `~/.agents/skills/`). For Claude Code, also copy `agents/kvemo-historian.md` to `~/.claude/agents/`.

For Claude.ai, download `kvemo.skill` from [Releases](https://github.com/karsawave/kvemo/releases) and upload it in Settings, Skills.

Needs Python 3.8 or newer, with no packages, and saved audit reports: from kwav 1.1.0 or newer, or in the [format below](#reports-from-other-tools). kwav itself does not have to be installed.

## Usage

```
/kvemo             overview
/kvemo SEC-13      timeline of one finding ID
/kvemo src/api     findings in matching paths
```

Plain questions work too: "which findings came back?" With kwav installed, `/kwav history` does the same. Any other agent or skill can start the `kvemo-historian` subagent. The script also runs on its own:

```
python -I skills/kvemo/scripts/history.py <project> [--find TEXT | --all] [--reports DIR]
```

## Reports from other tools

Name the file `<name>-YYYY-MM-DD.md` or `YYYY-MM-DD-<name>.md` and write each finding like this:

```
[HIGH] AUTH-7 Weak token
Location: src/auth.py:4

Fixed
- AUTH-7 Weak token (src/auth.py)
```

Put the files in `docs/audit/`, or pass `--reports`. Each `<name>` has its own history, so one tool never closes the findings of another. The full rules are in [SKILL.md](skills/kvemo/SKILL.md#report-format).

## What a status means

| Status | Meaning |
|---|---|
| open | in the last report that covered it |
| regressed | listed as fixed once, then reported again |
| fixed | listed under "Fixed" or "Fixed since last report" |
| not seen | absent from a later full report of the same source, but never listed as fixed |
| accepted | listed under "Accepted" |

A finding is one ID in one file. IDs that a report merged are counted together while they share the same history. The history shows what audits reported. Only a new audit checks the code.

## Related skills

kvemo works on its own. These skills from the same family are optional, and each has its own repo:

| Skill | Use it for |
|---|---|
| [kwav](https://github.com/karsawave/kwav) | Audit a whole project or one area, and save a report |
| [kvgate](https://github.com/karsawave/kvgate) | Verdict on a change before a merge or deploy |
| [kvmap](https://github.com/karsawave/kvmap) | What a change to a function or file can touch |
| [GuShot](https://github.com/karsawave/gushot) | Screenshots for user guides |
| [kvidi](https://github.com/karsawave/kvidi) | Videos, app demos, and tutorials |
| [kvarti](https://github.com/karsawave/kvarti) | Articles for a blog or website, with SEO and GEO metadata |

## Credits

The ideas of version history and flagging stale items come from [memora](https://github.com/agentic-box/memora) (MIT). kvemo contains none of its code. For a general agent memory, use memora.

## Contributing

Read [AGENTS.md](AGENTS.md) for the working rules and test commands. Bugs and ideas go in [issues](https://github.com/karsawave/kvemo/issues/new/choose). Changes per version: [CHANGELOG.md](CHANGELOG.md).

## License

[MIT](LICENSE)
