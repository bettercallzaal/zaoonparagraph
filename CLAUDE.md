# CLAUDE.md - ZAO on Paragraph

## What this is

The dedicated home for **The ZAO newsletter on Paragraph** (written and emailed from Paragraph, read at blog.thezao.com since 9 Nov 2026; the site is `api/` in this repo). All newsletter work lives here: drafting, editing, publishing to Paragraph, and distribution. Spun out 2026-07-07 so newsletter work has its own clean terminal, separate from the ZAOOS monorepo.

The ZAO newsletter: **400+ editions** across Year of the ZAO / Year of the ZABAL / ZTalent series. No paid supporter count is dated after July 2026 (78 then), so re-measure before quoting one. Daily build-in-public documentation. How editions ship is under "Immediate goal" below; the **zabalnewsletterbuilder** (Vercel daily-3 tool, live at zabalnewsletterbuilder.vercel.app; runbook = that repo's NEWSLETTER-UPDATE.md) only composes.

## Immediate goal (why this repo exists now)

**Flow decided 2026-08-25: the Paragraph MCP flow ships editions.** The bash
pipeline in `automation/` stays as the tested fallback and as the mechanical
voice/link gate. It has not posted an edition since Day 194 in July, and the six
editions published Jul 24 to Aug 24 all bypassed it. Full evidence in the README
under "How editions actually ship"; operating manual in
`docs/mode-c-mcp-playbook.md`.

What that leaves open:
- `published/` is the record of what went out. Keep it current - an edition that
  ships without landing here is drift.
- Onboard the @thezao publication as an EXISTING newsletter (not from scratch)
  if the onboarding assistant at app.paragraph.com/onboard is ever revisited.
- The zabalnewsletterbuilder daily-3 tool still composes; it does not post.

## Folders

| Folder | What |
|--------|------|
| `drafts/` | Newsletter drafts in progress (markdown) |
| `published/` | Shipped editions (archive of what went out) |
| `templates/` | Reusable formats (daily-3, deep-dive, recap) |
| `automation/` | Posting scripts, Paragraph API glue, distribution |
| `research/` | Newsletter strategy, Paragraph platform notes, growth |

## Voice + rules (non-negotiable)

- **ZAO voice = prose in the real voice, NEVER bullet lists.** The newsletter is written, not outlined. (Global rule: [feedback_zao_voice_prose_not_lists].)
- **No emojis. No em dashes.** Plain hyphens, text labels.
- After publishing an edition, generate socials in posting order (Firefly / X-GC / FC-GC / TG / Discord / LinkedIn / FB) as a clipboard - do NOT auto-post. (Global rule: [feedback_newsletter_socials_after_publish].)
- Spellings: The ZAO, WaveWarZ, ZABAL, COC Concertz, etc. (per the brand glossary).
- **New-reader rule (standing, ORD-2017):** open with one line for new readers on what The ZAO is, for example "New here? The ZAO is a community of creators and builders. Every day I write down what we built, so anyone can follow along." The first time a name appears (Sparkz, Hearth, Spark, ZAO Fractal, Respect, WaveWarZ, BCZ YapZ, guests and partners), say in one plain sentence what it is and link it. Each section answers what it is, what changed, and why it matters to the reader. Link every PR and page with its full URL. No unexplained jargon, and no price, investment or return language. Keep it short. Link names to [docs/glossary.md](docs/glossary.md) or to their own page.

## Boundaries

- **Never commit secrets.** Paragraph API keys, tokens, `.env` - all gitignored, injected at runtime only.
- **No PII / finance here** - that lives in `finance-hq`. This repo is newsletter content + tooling only.
- **PR-first for anything shared**, but this is Zaal's own repo - direct commits on a branch are fine for solo drafting.

## Apps in this folder

Sessions started in this repo load two connected apps: Paragraph and Notion. The list is `allowedMcpServers` in `.claude/settings.json`. Claude in Chrome still loads, so the cover steps work. If a job here needs another app (Gmail, Calendar, Canva, Linear, Slack), name the app in your report and stop at that step. Adding it is one line in that file, by PR.

## Related

- ZAOOS newsletter research: docs in `research/business/` (newsletter strategy, 957 reach playbook).
- `zabalnewsletterbuilder` (separate Vercel repo) - the daily-3 composer. It does not post.
- Paragraph publication: paragraph.com/@thezao (editor and emails). Reader site: blog.thezao.com.
