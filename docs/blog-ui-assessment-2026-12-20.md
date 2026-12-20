# blog.thezao.com: assessment and design direction (20 Dec 2026)

Order: ORD-2472. Zaal, 20 Dec: "I want the blog to become a beautiful, professional editorial home for the ZAO." This doc does that groundwork. It changes no code. Each improvement after it ships as its own PR, and the next one starts only after the last is merged or closed.

## What serves the blog (verified 20 Dec)

- **Repository:** this one, bettercallzaal/zaoonparagraph. The source is on `main` at 1186fd7, not on the working drafts branches.
  - `vercel.json` routes the blog host. `/` redirects to `/editions`. `/editions`, `/sitemap.xml`, `/robots.txt` and `/:slug` rewrite to `api/`.
  - `api/_blog.js` (177 lines) holds the shared fetch, sanitiser, CSS and page shell. `api/editions.js`, `api/post.js`, `api/sitemap.js` and `api/robots.js` are thin handlers.
  - Tests are in `automation/test-blog.js`.
- **History:** live since 9 Nov 2026, through PR #145 (the plan, `docs/blog-thezao-com-plan-2026-11-09.md`) and PR #147 (the renderer). PR #161 added the archive share card. This is option B, "Your own website": Paragraph keeps the newsletter, the subscribe page and RSS, and sends readers here.
- **Build:** there is no framework and no build step. These are plain Vercel Node functions reading `public.api.paragraph.com`, with no API key.
- **Deploys:** `scripts/vercel-ignore.sh` skips a deploy unless a build path changed. A docs-only PR such as this one does not deploy.
- **Live checks (curl, 20 Dec ~05:45 ET):**
  - `/` returns a 307 to `/editions`.
  - `/editions` returns 200 with time-to-first-byte 0.17 s and 10 KB.
  - An article returns 200 with time-to-first-byte 0.17 s and 6 KB.
  - The sitemap returns 200 and lists 424 URLs, which is 423 editions plus `/editions`.
  - `paragraph.com/@thezao/zm-day-352` returns a 301 to `blog.thezao.com/zm-day-352`, so old links land.

**Conclusion:** improve this site in place. Do not build another one.

## Screenshots of the current site (20 Dec)

| View | File |
|---|---|
| Archive, desktop 1280 | `docs/blog-ui/2026-12-20-editions-1280.png` |
| Archive, phone 390 | `docs/blog-ui/2026-12-20-editions-390.png` |
| Article (Day 352), desktop 1280 | `docs/blog-ui/2026-12-20-day352-1280.png` |
| Article (Day 352), phone 390 | `docs/blog-ui/2026-12-20-day352-390.png` |

How they were taken:
- **Headless Chrome, light colour scheme.** The dark scheme was not captured.
- **Phone shots** render the page inside a 390 px iframe. On Windows, headless Chrome will not open a window narrower than about 500 px, so a plain 390 px capture crops the right side and looks like an overflow bug. It is not one. In the true 390 px render the text wraps and nothing overflows.

## Visual identity to recover

From bettercallzaal/zao-brand, `visual/palette.md` and `visual/type.md`. This is the canon since 23 Jul 2026.

- **Navy `#022449`** and **gold `#fec107`** come from the ZAO logo.
- **Deep navy `#03182f`** is the page ground, with **light `#eaf0f8`** for body text.
- Headings are gold on brand surfaces.
- **Retired, do not use:**
  - slate and cream `#141e27` / `#e0ddaa`;
  - the old ZAOOS app navy and gold `#0a1628` / `#f5a623`;
  - `#0A0A0A` / `#FFD700`.
- **Type:**
  - system-ui for now. Space Grotesk is proposed but held, so no web font is loaded until Zaal locks one.
  - mono for data and meta.
  - one scale: H1 about 3.5rem/800, H2 2rem/700, H3 1.25rem/700, body 1rem/1.6, eyebrow 0.75rem uppercase with 0.18em tracking.
  - a measure of about 65 characters.
- **Logo:** `assets/brand/zao/` has `zao-logo-transparent-1000.png`, `zao-logo-512.png` and `zao-logo-400.png`. There is also a 10500 px master, which is too large to serve.
- **Daily covers:** the ZABAL Daily Designs Canva covers ("Year of the ZABAL / ZABAL / Day N", red and gold on purple) already sit on every recent edition through Paragraph's `imageUrl`. They are the strongest reusable artwork the blog has, and the archive shows none of them.

**The blog today uses none of this.** It is a neutral off-white page (`#faf9f6`) with a near-black dark mode, no logo and no gold. Nothing on it says The ZAO except the words.

## Candy's Impeccable work and whether it applies

What was found:
- **WaveWarZ redesign (Candy Toy Box).** Candy's redesign is built on the "Impeccable WaveWarZ Rebrand System": rules, tokens, 32 custom icons, colorways, components, and a `DESIGN.md` called "Night Broadcast". It is described in her update 10 on bettercallzaal/zaal-candy#9 (13 Dec) and lives in `CandyToyBox/wavewarz-redesign-handoff`, `design-system/`, on its PR #1 branch. The WaveWarZ sites keep a `.impeccable/design.json` sidecar.
- **ORD-2453 (Notion, 17 to 19 Dec).** This order assessed Impeccable (`pbakaus/impeccable`, Apache-2.0) for BCZ YapZ without installing it. It found:
  - install writes project skills and can add hooks that run outside model approval;
  - the signed-out CLI makes update and template fetches;
  - a signed-in CLI can upload `DESIGN.md` and screenshots;
  - its own `DESIGN.md` is a light paper theme that must not be copied onto a ZAO surface.
- **ZAOOS doc 2744 (DJ ZAO front page).** Its default is not to install another design skill without Zaal's yes.

Not found: a written recommendation from Candy about blog.thezao.com itself. I searched:
- Notion;
- the zaal-candy issues;
- every branch of this repo;
- the vault;
- GitHub code search.

UNCHECKED: if it exists elsewhere, such as a DM or a call, point me to it.

Applicability:
- **Adopt the method.** Write down the product (`PRODUCT.md`) and the design system (`DESIGN.md`) before restyling, then audit against them with P0 to P3 findings. That is how Candy's WaveWarZ system works.
- **Do not adopt Impeccable's tokens or paper theme.** They are not The ZAO's.
- **Do not adopt the WaveWarZ Night Broadcast system wholesale.** It is WaveWarZ's identity, not The ZAO's.
- **Do not install Impeccable as part of this work.** An install is a settings and hooks change. If Zaal wants it, it is a separate order, project-scoped, with no hooks, signed out and telemetry off, as ORD-2453 sets out.

## Assessment by area

**Severity:** P0 blocks reading. P1 hurts every reader. P2 is a real gap. P3 is polish. **Observed** means seen live on 20 Dec. **Read** means read in the source at 1186fd7.

| Area | Finding | Sev | Evidence |
|---|---|---|---|
| Identity | No logo, no navy and gold, and none of the brand type scale. The page could belong to anyone. | P1 | Observed; `CSS` in `_blog.js` |
| Archive (`/editions`) | Text-only list. The daily covers, the best artwork the ZAO has, are not shown. | P1 | Observed, editions-1280 |
| Archive | Three title formats side by side: "Year of the ZABAL - Day 348", "ZM Day 352: ...", "Day 319: ...". | P1 | Observed |
| Dates | Pairs share a date: 340/341 (Dec 7), 335/336 (Dec 2), 318/319 (Nov 15). See the next section. | P1 | Observed; publishedAt read via the Paragraph API |
| Homepage | `/` is the archive. There is no lead edition, no "start here", and nothing explaining The ZAO or the Year of the ZABAL beyond one line. | P2 | Observed |
| Navigation | Two header links ("The ZAO", "Subscribe"). There is no `<nav>`, no previous or next edition, and no way back to the archive from the end of an article except the header. | P2 | Read, `shell()` |
| Archive paging | "Older editions" uses an opaque cursor. Nothing goes back to page 1 or jumps to a month. 423 editions sit behind 15 pages of 30. | P2 | Read, `listPage()` |
| Search | None. | P2 | Read |
| Categories | None. Paragraph `categories` is empty on the posts read (Day 335, 340, 353), so there is nothing to group by yet. Series such as Creator Awards and Year of the ZABAL could come from title patterns first, then from Paragraph tags once Zaal sets them. | P2 | `get-post` on 3 posts |
| Creator Awards | No home. Day 353 is the first award. A `/awards` page needs only a list, and should wait until there are at least two. | P3 now | n/a |
| Year of the ZABAL | No series page or progress indicator, such as "Day 352 of 365". | P3 | n/a |
| Historical editions | All 423 are reachable and the sitemap is complete. Older series (Year of the ZAO, ZTalent) are not labelled as such. | P3 | Sitemap count |
| Article page | The cover image has `alt=""`, though Paragraph supplies `imageAlt` ("Year of the ZABAL, Day 353"), so the alt is thrown away. | P2 | Read, `postPage()`; observed `alt=""` |
| Author | No byline. Every edition is signed in the body ("- BetterCallZaal on behalf of the ZABAL Team"), but the page carries no author markup. | P3 | Observed |
| Reading | Body at 18px/1.65 in a 680px column reads well. The cover renders below the meta line, so on a phone the first screen is title plus cover. Good. | OK | Observed, day352-390 |
| Mobile | No overflow at a true 390 px. The header wraps cleanly. | OK | Observed |
| Accessibility | No skip link and no `<nav>` landmark. Colour contrast in both schemes is above AA: muted `#5c5c56` on `#faf9f6` and `#9a9a95` on `#0b0b0c`, computed from source hexes rather than sampled pixels. No screen-reader pass was done. | P2 | Read |
| Performance | 0.17 s TTFB, 6 to 10 KB HTML, inline CSS, no JS, no web font. Already fast. The cover is the only heavy asset; it has no `width`/`height` (layout shift) and no `loading`/`decoding` hints. | P3 | curl; read |
| SEO | Canonical, OG and Twitter tags, sitemap and robots are present. Missing: `article:published_time`, JSON-LD `Article`, an `og:type` of `website` on the archive (it says `article`), and an author. | P2 | Read; `grep` of live HTML (0 JSON-LD, 0 published_time) |
| Paragraph integration | Works. Every fetch is the public API with a 5-minute edge cache and stale-while-revalidate. Old paragraph.com links 301 here. Subscribe and RSS stay on Paragraph. | OK | curl |

## Edition date vs publication date, without rewriting history

Read from the Paragraph API on 20 Dec:
- Day 340 `publishedAt` = 07 Dec 10:44 UTC, about 5:44 AM ET.
- Day 335 `publishedAt` = 02 Dec 10:34 UTC.

Day 340 is 6 Dec and Day 335 is 1 Dec. Both went out the morning after their own day, alongside the next day's edition. So the clashes are true publication dates. There is no time-zone bug.

Proposal:
- **Never change `publishedAt`.** Paragraph's `update-post` can backdate a post, and that would rewrite the record. It stays untouched.
- **Show two dates where they differ.** An eyebrow carries the edition's own date: "Day 340 · Sun Dec 6, 2026". A quieter meta line gives "Published Dec 7, 2026, 5:44 AM ET" from `publishedAt`. When they match, show one.
- **Derive the edition date only when it is safe.** The rule: the title or slug names a day number N, the series is Year of the ZABAL (2026), and day N of 2026 falls within 3 days before `publishedAt`. Otherwise show only the publication date. The rule cannot invent a date for an edition it cannot place, such as older series or ZTalent.
- **Mark it up honestly.** `datePublished` in JSON-LD and `article:published_time` keep `publishedAt`. The edition date is display text only.

## Design direction: "The ZAO, in print"

An editorial home in the brand's own colours, built around the daily covers.

- **Ground and type:**
  - deep navy `#03182f` page with `#eaf0f8` body text;
  - gold `#fec107` for the masthead, eyebrows, links and focus rings;
  - the brand type scale on system-ui, with mono for dates, day numbers and meta.
  - The light scheme keeps the brand: paper ground, navy text, gold as a rule colour only, because gold text fails contrast on paper.
- **Masthead:** the ZAO logo (`zao-logo-400.png` from zao-brand, served from this repo), "The ZAO", and the line "Building in public, every day". Navigation: Editions · Year of the ZABAL · Creator Awards (once there are two) · Subscribe.
- **Archive:**
  - the newest edition leads with its full cover;
  - every other edition is a row with a small cover thumbnail, the eyebrow ("Year of the ZABAL · Day 348 · Dec 13"), a headline and the subtitle.
  - **One title format:** the headline is the part after "Day N:" when there is one, otherwise the subtitle. The day number moves into the eyebrow. This is display only. Paragraph titles, `<title>` and `og:title` keep the original title, so no metadata changes.
- **Article:**
  - the same eyebrow, the headline as H1, the subtitle and the cover with its real alt text;
  - the body in a 65-character measure;
  - at the end, the subscribe button and previous and next edition links.
- **Restraint:** no web font until Zaal locks one, no JavaScript beyond what is needed (search may need a small script), no animation, and no new colours.

## Improvements, one PR each, in order

1. **This doc** (docs only, no deploy).
2. **Archive and article upgrade.** One title format in an eyebrow, cover thumbnails on the list, edition date vs publication date, the cover's real alt text, and image `width`/`height`. These are the three things Zaal named first.
3. **Brand pass.** Navy and gold tokens, the masthead with the logo, the type scale, a skip link and a `<nav>` landmark.
4. **SEO and structure.** JSON-LD `Article` with `datePublished` and author, `article:published_time`, `og:type website` on the archive, and previous and next links.
5. **Year of the ZABAL page.** The series index with a "Day N of 365" marker, built from the posts list.
6. **Search.** A first version filters titles and subtitles over the sitemap list, with no new service.
7. **Creator Awards page,** once a second award is published.
8. **Categories** from Paragraph tags, once Zaal decides to tag.

**Each code PR** (2 to 8):
- adds tests to `automation/test-blog.js`, with a red control;
- attaches before-and-after screenshots at 1280 and 390;
- gets an exact-head grade from a lane that did not write it;
- merges only by Zaal, with no deploy before his merge.

**Preserved in every PR:**
- every existing URL;
- the canonical tags;
- the sitemap and robots;
- the RSS link;
- the subscribe links to Paragraph.

## Acceptance tests for PR 2

1. Every archive row shows "Day N" in an eyebrow and a headline. No row shows "Year of the ZABAL - Day N" as its headline.
2. `<title>` and `og:title` on each article page are byte-identical to the Paragraph title.
3. Day 340 shows "Dec 6" as its edition date and "Published Dec 7" as its publication date. Day 341 shows one date, Dec 7.
4. A post with no day number, or one outside the 3-day window, shows only `publishedAt`.
5. A row whose post has `imageUrl` shows it with alt text. A post without one shows no broken image.
6. The article cover's `alt` equals Paragraph's `imageAlt` when present.
7. `/editions`, `/{slug}`, `/sitemap.xml` and `/robots.txt` return the same status codes as before, for the same URLs.
