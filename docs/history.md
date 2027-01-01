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

# Moved here on January 1, 2027

Both sections came out of the README word for word when [daily-workflow.md](daily-workflow.md) became the one description of the work. Kept as the record, not as instructions.

## Daily flow (decided 2026-11-29, ORD-1100)

Zaal approved this on 2026-11-29 at 18:28. It replaces every earlier description of
who edits Paragraph. The repo is the source of truth; the Mac Claude pane is the only
thing that writes to Paragraph.

1. **Codex drafts in the repo.** A Codex lane on the Mac writes the edition to
   `drafts/` and runs `automation/check-voice.sh` and `automation/check-links.sh`.
   The draft opens with `zm`, signs off `- BetterCallZaal on behalf of the ZABAL Team`,
   has no em dashes, and has no betting, trading, price, raise or investment words
   (that last check is manual; the script does not test it). Every number, name and
   result comes from a live source, never from memory. Codex never touches Paragraph.
2. **The Mac writes to Paragraph through the official MCP.** The Mac pane creates
   the post with `create-post` (status draft, `sendNewsletter` false) or, for an
   existing draft, reads it with `get-post` and sends the whole document back with
   `update-post` `bodyJson`, so buttons and embeds survive. It re-reads with
   `get-post` and runs `automation/check-readback.py` against the draft file.
   The link it gives Zaal comes from `automation/editor-url.py`: the MCP
   `editorUrl` is `https://paragraph.com/editor/<id>`, and the editor he opens
   is `https://app.paragraph.com/editor/<id>`. Operating detail:
   `docs/mode-c-mcp-playbook.md`.
3. **Zaal reviews and sends one fix message.** He reads the preview in Paragraph and
   sends all fixes to the Mac in one message. Only the Mac edits. Paragraph's chat
   agent gives suggestions only. The Desktop and Max chat never edit drafts.
4. **Zaal publishes.** Nothing else publishes, schedules or emails an edition.
5. **The Mac drafts the socials.** From the published post, the Mac drafts the X post,
   the X article and the LinkedIn post as Paragraph content drafts grouped with the
   post (`create-post-content-bucket`, then `create-content`). LinkedIn links go in
   the first comment. Zaal posts them.

After step 4, record the edition in `published/` (`automation/record-edition.py`).

Earlier status notes and the August flow decision are in [docs/history.md](history.md).

## Workflow example (the bash fallback, not the current habit)

The canonical flow is the MCP one - see `docs/mode-c-mcp-playbook.md`, and
`docs/case-study-day230.md` for a worked edition. The sequence below is the
fallback path. It works and it is safe, but no edition has shipped through it
since Day 194 in July.

1. Visit zabalnewsletterbuilder.vercel.app and compose a daily-3 issue.
2. Copy the output and paste it into a new file: `drafts/2026-07-14-day-195.md`.
3. Run `automation/check-voice.sh drafts/2026-07-14-day-195.md` to validate tone and formatting.
4. Run `automation/create-draft.sh drafts/2026-07-14-day-195.md` to push it as a draft to Paragraph.
5. Review the draft in the Paragraph editor (app.paragraph.com) for any final tweaks.
6. Make edits locally and re-run `automation/update-draft.sh <post-id> drafts/2026-07-14-day-195.md` to sync.
7. When ready, publish on Paragraph's UI.
8. Run `automation/archive-issue.sh drafts/2026-07-14-day-195.md` to move it to `published/` and sync tracking.
