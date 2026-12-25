# Mode C playbook - driving Paragraph through the MCP

Operational knowledge from the Day 230 finals edition build (2026-08-18), where the
entire edition - text restructure, three inline images, cover, callout, button,
links, two tweet embeds - was assembled without Zaal touching the editor. Everything
below was hit live; nothing is speculation.

The MCP tools are `mcp__paragraph__*` (hosted MCP, browser auth - see ZAOOS doc 429).
The bash scripts in `automation/` remain the batch path; the MCP is the interactive
path and can now do everything they do except thumbnails-from-template.

## Lane start: is the connection signed in (ORD-2321)

The hosted connection is a browser sign-in that Claude Code holds per machine. It
lapses, and until this step existed the first sign was a draft that could not be
made. How long a sign-in lasts is not measured yet.

At the start of the lane, before any draft is due, run:

```
python3 automation/check-connection.py --machine Desktop
```

It reads the `paragraph` line of `claude mcp list` and gives one of four answers.
Only a server named exactly `paragraph` counts, because the lane's tools are
`mcp__paragraph__*`. Another name at the Paragraph address is `NOT KNOWN`.

| Answer | Exit | What the lane does |
|---|---|---|
| `CONNECTED` | 0 | Carry on. |
| `WARN` | 1 | Post the printed warning once, where Zaal reads what waits on him, then carry on with work that needs no Paragraph. |
| `LAPSED` | 1 | Already warned in the last 24 hours. Do not post again. |
| `NOT KNOWN` | 2 | The state could not be read. Report it as not known. It is not a pass. |

The step only reads. It never signs in, never opens a browser, never reads a token
file and never tries another way in. Signing in is Zaal's: `/mcp` in Claude Code on
that machine, pick paragraph, sign in. The warn-once marker is
`automation/.connection-warned.json`, per machine and gitignored. It is written
only after the warning was really printed. The check warns again 24 hours after
the last warning, or after a run that saw `CONNECTED` (which clears the marker).
A marker dated in the future, or one that cannot be read, warns too.

Nothing runs this on a timer. It runs when the lane starts and someone, or the
lane's own start instructions, calls it.

## The core loop

1. `get-post` with `id: <postId>` (NOT `postId` - the param is `id`, or
   `publicationSlug` + `postSlug`). Read the Tiptap `json`. The `markdown` field is
   LOSSY - embeds and images degrade; never edit from it.
2. Build the full replacement doc json.
3. `update-post` with `id` and `bodyJson` (NOT `json` - a wrong param name is
   silently ignored and the tool answers "No updatable fields were provided").
   `title` updates in the same call.
4. Re-read `get-post` and run `automation/check-readback.py` on that result
   before telling anyone it is done. A success reply is not a check.

The concurrency guard fires if the writer edited in the browser after your last
read: re-read, find their change, preserve it, re-apply. Never force.

## Editor link (checked 2026-12-16)

`create-post` and `update-post` return `editorUrl` as
`https://paragraph.com/editor/<id>`. That string is built in
`@paragraph-com/mcp` 4.2.0 (`PARAGRAPH_FRONTEND` is `https://paragraph.com`).
`get-post` does not return `editorUrl` at all. A request to
`https://paragraph.com/editor/<id>` answers 307 and lands on
`https://paragraph.com/login`. The editor Zaal opens is
`https://app.paragraph.com/editor/<id>`, which answers 200 before sign-in.

Do not hand over the MCP `editorUrl`. Run it through the normalizer, which
also accepts a bare post id:

```
python3 automation/editor-url.py 'https://paragraph.com/editor/<id>'
python3 automation/editor-url.py <id>
```

Both print `https://app.paragraph.com/editor/<id>`. A reader URL
(`blog.thezao.com`, or `paragraph.com/@thezao/<slug>`) is refused. The desk's
Open editor link uses the same app host.

## Read-back after a save (checked 2026-12-16)

`update-post` ignores a body that was not sent as `bodyJson`, and the reply
can still look like success. `update-draft.sh` says the same about its own
response: no status, no body. Day 349 is the case. On 2026-12-16 that draft
was still status `draft` (id `gzTAyN6mQ2tLvSPRHgcm`). This repo has no Day 349
source file, so nothing on disk could have been compared to it, and the body
then on the draft was about the same listen-and-play work as its subtitle.
The next save still has to be compared. The script does not call Paragraph.

1. `get-post` with `id` and `includeContent` true. Save the whole result as JSON.
2. The draft file needs an H1, a `zm` line, and a subtitle comment, either
   `subtitle:` inside the header comment or `SUBTITLE (Paragraph field):`.
3. Run `python3 automation/check-readback.py drafts/<file>.md <get-post.json>`.

A pass means the saved post is still a draft, `scheduledAt` is unset,
`sendNewsletter` is not true, and the title, subtitle and hrefs match the file.
Each block must match by kind (paragraph, heading level, bullet or numbered
item, quote, divider) as well as text, with links and bold on the same words.
The script exits 2 on what it cannot compare: a draft line with an image, table,
code, italic, HTML, a nested list or a `paragraph-id` line in another shape, or
an image, button, video, code block, line break or italic in the saved document.
A link added to a bare web or email address, pointing at that same text, is
accepted. A line that is only an address and was saved as an embed exits 2.
Paragraphs are read from the Tiptap `json` (a string or an
object; `get-post` returns a string). Markdown is the fallback only when
`json` is missing, and then the script says embeds were not compared and does
not pass. Exit 1 names the first paragraph that still differs, which is the
old-text failure. Exit 2 means the check could not run, or part of the
read-back is UNKNOWN. Nothing in the script writes.

`--expect published` is only for a post Zaal has already published. The save
of a draft uses the default.

## Read-only tools, and the ones that stay untouched

The hosted server is `https://mcp.paragraph.com/mcp`. These reads are in
scope. None of them publish, schedule, or email.

- `get-me`, before a long run: plan, credits used, emails used. Do not copy
  that payload into the repo. It is account state, not an edition.
- `analytics-query`, with SQL from `automation/edition-snapshot.py <post-id>`.
  The script prints two statements and does not run them. The first is the
  lifetime row on `post_analytics_summary` (sends, unique opens, unique
  clicks, views). The second is recipients, opens at 24h and 72h, and
  clickers at 24h and 72h. Opens use `newsletter_metrics.first_opened_at`.
  There is no `first_clicked_at`. Clickers use
  `newsletter_link_clicks.created_at`, the row's first recorded click.
  Both statements were checked against `analytics-schema` on 2026-12-16.
  An empty (NULL) value in the second is unknown, not 0: no send was found,
  or the 24 or 72 hours are not over for every send.
  Recipients, opens and clickers count people: `subscribing_user_id` is used
  only inside `COUNT(DISTINCT ...)`. Do not select it, and do not add
  `is_opened_code`, email, or wallet.
  The post id is `posts.firestore_id`, not the numeric `posts.id`.
- `analytics-search-ai` for search and AI visits. That report is not in the
  SQL schema. Use `period` `weekly` or `all`, and read `topContent` for the
  edition's slug. Crawler fields are empty when `crawlerTrackingAvailable`
  is false, which means there is no custom site being tracked.
- `list-schedule` for the calendar, from 30 days back to 30 days ahead.
  Read it. Do not call `approve-entry`, `approve-all-entries`, or
  `launch-agent-run`.
- `get-post-content-bucket` before any social draft, so a second set is not
  created. After repurposing, the group should hold a `tweet`, an
  `x_article`, and a `linkedin`. `get-content-bucket` and
  `list-content-buckets` are the same read when you already have the id.
  `create-post-content-bucket` creates the group. Use it only when Zaal has
  asked for the social drafts, which is what `build-socials.py --write-drafts`
  already does.
- `send-test-email` sends a preview of a draft to the publication owner and
  to nobody else. Agents do not call it. Zaal sends the test.

`analytics.sh` remains the weekly warehouse read. It is the same
`POST /api/v1/analytics/query` endpoint, with a key, and its default queries
are publication-wide. The snapshot script is the per-edition one.

## X article guardrails (checked 2026-12-16, not by updating one)

Do not `update-content` an X article after its cover is on. The MCP content
schema in package 4.2.0 has no `coverImageUrl` field, `additionalProperties`
is false, and `media` is rejected. `body` replaces the whole artifact, so an
update cannot send the cover back. The REST content doc the same day lists
`coverImageUrl` as optional and says images added in the app are kept. Those
two descriptions disagree. This lane did not call `update-content`, so the
drop was not re-tested. `build-socials.py` already refuses to update a draft.
The cover is added in the app, by Zaal. A text fix after that is a new draft,
or his own edit, not an MCP update.

`canonicalUrl` on an X article fails the in-app check unless that same URL is
a markdown link in the body. The MCP schema says so, and the app validates
the same way. `build-socials.py` sets `canonicalUrl` to the edition URL and
refuses an X article where that URL is only a bare string. A markdown link
`[Day N](https://blog.thezao.com/<slug>)` is the form that passes.

## Image hosting - the sandbox-path trap and the laundering trick

The Paragraph AI agent (Mode B) will insert attached images as
`src: "/mnt/workspace/uploads/x.jpg"` - ITS OWN sandbox path. The editor renders
them, the published email breaks them. Check every image src for
`storage.googleapis.com/papyrus_images/` before trusting an image.

To get a local file onto Paragraph's real storage without the agent:

1. Upload it as the post's COVER (the hidden file input in the editor side panel -
   find it with the browser tools, never click Upload, which opens a native picker).
2. `get-post` - the `imageUrl` field is now the hosted
   `storage.googleapis.com/papyrus_images/<hash>` URL. Save it.
3. Repeat per image, then upload the REAL cover last.
4. `update-post` writing each `{"type":"image","attrs":{"src":"<hosted url>"}}`.

## The chat input swallows messages typed at COORDINATES - use a ref (found 2026-09-06)

Four messages to the Paragraph chat vanished this session: typed, Return pressed, thread
unchanged, input still showing its placeholder, **no error of any kind.** The old playbook
note blamed focus loss after every send. That was not the cause.

**The real cause is that the app resizes its own window between screenshots.** Two
consecutive captures came back 1564x784 then 1565x785, and the chat pane reflows with it.
A coordinate read off the previous screenshot lands a few pixels out - in the message list
instead of the textbox - and typing into a non-input swallows the text silently.

**The fix that works: address the input by element reference, never by coordinate.**

```
find  -> query "the chat message input box"   -> returns e.g. ref_111
computer left_click with ref: "ref_111"       (NOT coordinate)
computer type  ...
screenshot to confirm the text is visibly in the box
computer key Return
screenshot to confirm the send - look for "Mulling it over" or the message in the thread
```

Clicking by ref succeeded on the first try after four coordinate attempts failed. Same
applies to any control in this app: `find` first, click the ref.

Related, and the reason this is so easy to miss: **the chat panel renders a STALE copy of
the post.** After editing the draft in the editor, the chat pane still showed the previous
body, including a Saturday placeholder that had already been replaced. Judge the draft
only from the right-hand editor panel or a `get-post`, never from the chat's echo.

## The signature becomes a bullet on markdown paste (found 2026-09-05)

Pasting an edition's markdown into the editor converts it to rich text correctly for
every node EXCEPT the sign-off. `- BetterCallZaal on behalf of the ZABAL Team` is
valid markdown for a list item, so the editor renders it as a **bulleted list**.

**Every published edition renders it as a plain paragraph with a literal hyphen** -
verified against the live Day 246 post, not from memory. So the paste is wrong and
must be repaired every time.

`Cmd+Shift+V` does NOT fix it - in the Paragraph editor the plain-text paste silently
did nothing and left the line empty.

**What works:**

1. Triple-click the bullet line, `Delete`, then `Backspace` to lift out of the list.
2. Type the text with a LEADING SPACE and no hyphen:
   `" BetterCallZaal on behalf of the ZABAL Team"`.
3. `cmd+Left` to the line start, then type the single character `-`.

The list input rule fires on typing a SPACE after `-`, never on the hyphen itself, so
inserting the hyphen last is what defeats it. Check the rendered line before moving on.

## Tweet embeds

The `twitter` node carries a large `tweetData` blob the editor builds on paste -
do not hand-author it. Two working paths:

- Paragraph AI agent: attach nothing, send one single-line chat message with the
  bare `https://x.com/<user>/status/<id>` URLs and EXACT placement ("directly after
  the callout box in the section X"), plus "do not change any text" and "do not
  publish". Verify placement in `get-post` json after.
- Editor UI: `+` toolbar menu, Embed block, paste URL.

## Node types that work in `bodyJson` (verified on this publication)

`paragraph`, `heading` (levels 1-3, attrs include `textAlign`), `image`,
`horizontalRule`, `callout` (`attrs: {type: "info"}`, renders a boxed info block in
email and web), `customButton` (`attrs: {href}`, content is bold text - renders as a
real button), text marks `bold`, `italic`, `link` (`attrs: {href}`). A wider
catalogue observed across other live publications is in
`paragraph-node-catalogue.md`.

## Mode B chat traps (when the browser agent is unavoidable)

- The chat input LOSES FOCUS after every send. A `type` without a preceding click
  goes nowhere, silently. Click the input, type, SCREENSHOT to confirm the text is
  in the box, then press Return. The screenshot step caught a swallowed message the
  same night this playbook was written.
- The input submits on any newline - messages must be one unbroken line.
- The chat reply is not the draft. Judge only the editor panel or the `get-post`
  json.

## Facts stay gated

The fact gate from the newsletter skill binds in every mode: every number, name,
and handle from a live fetch (`zabalgamez.com/api/submissions?feed=projects` for
counts - `?feed=builders` is a partial view; `zabalgamez.com/data/points-roster.json`
for handles). Publishing is Zaal's, always - the MCP never publishes and every
agent instruction ends "do not publish".
