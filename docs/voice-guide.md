# Voice guide - running corrections log (durable copy)

Line-level corrections Zaal makes while working editions land first in the live
capture file `~/.zao/drafts/zaal-voice-guide.md`, then get folded here with the
before/after and the principle each one teaches. The voice compounds from real
edits, not guesses.

The mechanical rules are already enforced by `automation/check-voice.sh` and the
voice source of truth is `~/Documents/zabalgames/docs/newsletter-template.md` -
this file only holds judgment calls those cannot encode.

## Standing judgment calls

- Announcement vs daily voice is decided BEFORE drafting: a piece carrying a
  deadline, decision, or number that matters is an announcement - sentence case,
  numerals, real punctuation. Since 2026-11-01 the daily also uses the recent
  style, with sentence case and commas: Zaal's question on it went unanswered and
  its default stands. The lowercase zero-comma staccato is `check-voice.sh --strict`.
  (Cost six rewrite passes on the Day 223 edition to learn.)
- New-reader rule (ORD-2017): open with one line for new readers on what The
  ZAO is; the first time a name appears (Sparkz, Hearth, Spark, ZAO Fractal,
  Respect, WaveWarZ, BCZ YapZ, guests and partners), say in one plain sentence
  what it is and link it; each section answers what it is, what changed, why it
  matters to the reader; link every PR and page with its full URL; no
  unexplained jargon, no price, investment or return language; short. Terms
  are defined in `docs/glossary.md`. The opener sits under the `zm` line, so
  `check-voice.sh` is unchanged: the new-reader line is a human check.
- The subtitle carries the news; the archive is the strongest receipt; name
  people over ranking them.
- Receipts over adjectives: a finalist line is built from their actual
  submission entries (titles, counts, live links), never from vibes.

## Reader rules

From the December 2026 editorial direction, kept for 2027. No script can check these.

- The title says what the edition is about, in plain words.
- The person and the work come first. The ZAO and Zaal follow.
- Write for someone who joined today. Explain a project or an idea the first time it appears.
- Say why it matters to the reader. Reporting activity isn't enough.
- One ask per edition.
- Close the loop on a promise: done with proof, given a new date, or dropped plainly.
- No promises about returns or earnings.

## Corrections log

| Date | Before | After | Principle |
|---|---|---|---|
| 2026-08-17 | "The six" as four flat lines | one subsection per track, one-two receipt lines per finalist | richer means receipts per person, not more adjectives |

(append downward)
