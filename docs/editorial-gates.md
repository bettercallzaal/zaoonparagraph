# Editorial gates - one source, two verdicts

How a daily edition goes from facts to a draft Zaal can publish. It ties together tools
this repo already has. Only Zaal publishes or posts (level 10, 2026-12-14); this flow stops
at a checked draft and the editor link `https://app.paragraph.com/editor/<id>`.

## One source per edition

The only source is `drafts/YYYY-MM-DD-day-N.md`. Chat copies, pane pastes and the Paragraph
editor are not sources. The header comment (see `templates/daily-3.md`) holds:

| Field | Meaning |
|---|---|
| `edition` / `date` | Day number and Eastern date |
| `paragraph-id` | The Paragraph post id. Set once. check-readback fails a read-back of any other post |
| `approval` | `DRAFT`, `APPROVED`, `SKIPPED`, `SCHEDULED` or `PUBLISHED` |
| `source-commit` | The commit of this file that the approval names |
| `sources` | The claim-to-source table for Gate 1 |
| `category` / `ask` | Category (the scorecard list) and the one reader ask |
| `distribution-planned` / `distribution-published` | Channels planned at draft, and what actually went out. Copied to the Notion edition scorecard, where Grok Main adds the measurements |

An approved file is never overwritten in place. A change after approval is a new commit that
sets `approval: DRAFT`, and goes back through both gates. A skipped day keeps its file and
its Paragraph draft, with `approval: SKIPPED` and a one-line reason. It is never published to
fill a gap and never deleted.

## Gate 1 - facts

One row per claim in the `sources` header, each with a direct link, and the level its evidence
reaches:

- merged: a merged PR, link and merge time
- deployed: a successful deploy on that merge commit
- live-tested: someone used it on the live site (who, when, what device)
- proposed: an open PR or a plan, written as not shipped

The edition's wording may not claim more than the row's level. Artist and person credits match
their original report (quote it in the row). Gate 1's verdict is graded on its own, by a lane
that did not write the draft, from the sources table and the body only.

## Gate 2 - mechanics

Gate 2 runs the scripts, which already exist:

1. `automation/check-voice.sh drafts/<file>.md`
2. `automation/check-links.sh drafts/<file>.md` (every link answers)
3. Save the draft through the MCP (`bodyJson`, never `status`), then save a `get-post` result
   and run `python3 automation/check-readback.py drafts/<file>.md <get-post.json>`.
   It compares status, schedule, sendNewsletter, title, subtitle, every paragraph, links in
   both directions, and the post id against `paragraph-id`.
4. Socials only after the edition is live: `automation/build-socials.py`.

Gate 2's verdict is pass or fail on those outputs. It says nothing about whether the facts are
true. Both gates must pass, at the same `source-commit`, before an edition is handed to Zaal
as ready. The hand-over names both verdicts and the editor link.

## Published records

`automation/record-edition.py <post-id>` writes the record from Paragraph's own public API and
live body, never from a hand copy. Run it only for a post the public API lists as published.
Record PRs go in day order. A day with no published post stays absent from `published/`; its
draft's `approval` line says why (skipped, unpublished, scheduled).

## The daily run, end to end

This is the order the `newsletter` skill follows. Each step reuses a skill or script that
already exists; nothing here is a second workflow.

| Step | What | Reuse |
|---|---|---|
| 1 Research | Merged PRs since the last published edition, in the project repos (Sparkz, DJ ZAO, BCZ YapZ, WaveWarZ, ZOE and the rest) | `gh pr list --state merged --search "merged:>=<last publish>"` per repo; `automation/collect-wins.sh` for local paths |
| 2 Story | Pick the one strongest reader-facing change; keep the rest as future material in the draft header under "Not claimed" | newsletter skill, "Substance beats format" |
| 3 Facts | Gate 1 sources table | this doc |
| 4 Draft | `drafts/YYYY-MM-DD-day-N.md` from `templates/daily-3.md` | newsletter skill STEP ZERO, `zaal-voice` |
| 5 Voice | `docs/voice-guide.md`, `docs/glossary.md` | check-voice |
| 6 Cover | The day's cover from the ZABAL Daily Designs file | `zabal-cover` skill |
| 7 Mechanics | Gate 2 | this doc |
| 8 Read-back | `check-readback.py` on a saved `get-post` | this doc |
| 9 Approval | Zaal publishes. The hand-over is both verdicts plus `https://app.paragraph.com/editor/<id>` | level-10 rule |
| 10 Record | `record-edition.py` after the public API lists the post | this doc |
| 11 Socials | After the edition is live, drafts in its bucket, never posted by an agent | `build-socials.py`, `socials` skill |
| 12 Cost | No Paragraph AI writing or image generation while monthly credits are low (Mode B of the newsletter skill is off until the credits reset). Note credits used, if any, in the draft header | - |
