# History: how the newsletter shipped before the 29 Nov 2026 daily flow

Moved out of the README on 5 Dec 2026, so the README tells one story (the daily flow, ORD-1100). Kept as the record.

## Status (2026-08-25)

The newsletter is shipping. This repo is the home for craft, record and checks -
it is not the thing that pushes editions to Paragraph.

- Live cadence: six editions published between 2026-07-24 and 2026-08-24 (Days
  205, 209, 215, 223, 231, 236). All six are archived in `published/`.
- None of those six went through this repo's bash pipeline. See the flow
  decision below.
- `drafts/` is empty. The five July dailies that sat there (Days 190-194) were
  triaged and archived on 2026-08-19 as unpublishable by construction - see
  `drafts/archive/TRIAGE.md`. Their Paragraph drafts are still sitting
  unpublished on Paragraph; deleting them is Zaal's call.
- `drafts/` being empty no longer makes the health checks vacuous.
  `automation/test-all.sh` covers queued drafts, archived drafts and the
  published record, and treats an empty check set as a failure rather than a
  pass. `automation/status.sh` reports the queue and then compares what is live
  on Paragraph against `published/`, exiting non-zero when an edition shipped
  without landing here.

## How editions actually ship (decided 2026-08-25)

**The MCP flow is canonical. The bash pipeline in `automation/` is not the
posting path.**

CLAUDE.md asked for one flow to be picked. The record picks it:

- Not one of the six published editions has an entry in
  `automation/post-ids.json` from `create-draft.sh` - and that script records an
  id automatically on every push, so a bash push cannot happen silently.
- Not one of the six has a source file in `drafts/` or a content commit in this
  repo's history.
- `docs/case-study-day230.md` documents Day 231 being assembled end to end
  through the Paragraph MCP plus browser agent, down to the post id.

So: Day 231 is proven MCP. The other five are proven not-bash - they shipped
outside this repo and the exact surface was never recorded. Either way the bash
pipeline has not posted an edition since Day 194 in July.

What each part is for now:

| Part | Role |
|---|---|
| Paragraph MCP + `docs/mode-c-mcp-playbook.md` | how editions get built and published. Canonical. |
| `docs/craft-research.md`, `docs/voice-guide.md`, `templates/` | what an edition has to be |
| `automation/check-voice.sh`, `check-links.sh` | mechanical gates, runnable against any draft regardless of how it will ship |
| `published/` + `automation/post-ids.json` | the record of what went out |
| `automation/create-draft.sh`, `update-draft.sh`, `archive-issue.sh`, thumbnails | working fallback path. Tested, safe, unused since July. Keep it, do not assume it ran. |

The rest of the bash commands below are documented as that fallback, not as the
daily habit.

