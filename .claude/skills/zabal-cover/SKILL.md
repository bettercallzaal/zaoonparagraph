---
name: zabal-cover
description: Make the daily Year of the ZABAL cover. Change the day number in the ZABAL Daily Designs Canva file with Claude in Chrome, download that one page, and put it on the Paragraph draft. Trigger - /zabal-cover, "make the cover", "change the day in Canva".
---

# zabal-cover - the daily cover, from Canva to the Paragraph draft

First run: Day 304, 2026-10-31, on Zaal's ask. Everything below is marked by whether that run proved it.

## Inputs

- **Day number:** the day of the year of the edition's date, not today's: `date -j -f %Y-%m-%d <edition-date> +%-j`. An edition finalised the evening before carries tomorrow's number. Never typed from memory.
- **Design:** ZABAL Daily Designs (11 pages, 900 x 600). Zaal changed sharing to "can view" on 2026-10-31, so the cover edit runs under his own Canva login in his Chrome, not through a link. Whether the old link now opens view-only was not confirmed: a logged-out test hit Canva's bot wall. Treat any share link as a secret. If one is needed, Zaal saves it with `zao-env save canva-zabal` under the key `CANVA_ZABAL_DESIGN_URL`. Never write it in this repo, a PR, a status file or a message.
- **Draft:** the edition's editor link on app.paragraph.com, not paragraph.com.

## Steps

Use `mcp__claude-in-chrome__*` on Zaal's logged-in Chrome, in a new tab.

1. **Open the design and read page 1.** Find it by name from canva.com under his login (not yet run this way). Page 1 read "DAY 303" on the first run. If it does not read yesterday's number, stop and ask, because someone else may have changed the file.
2. **Change the number (proved).** Double-click the Day label, press `cmd+Right`, delete the digits that change, type the new ones, then click off the canvas. Only the last digit changed on the first run. Crossing a ten, such as 309 to 310, needs more digits replaced (not yet run).
3. **Check it.** Screenshot and read the label before downloading.
4. **Download one page (proved).** Share, Download, PNG, then **This page (1)**. The panel defaults to **All**, so zoom in and confirm the selection before pressing Download.
5. **Check the file.** Look in `~/Downloads` for a file newer than step 4, and open it to read the number. Canva's "Completed" toast does not prove a file landed.
6. **Put it on the draft (NOT proved).** Only after Zaal's tap, or his word for this edition: open the draft and locate the cover's file input with `find`. Pass the path to `mcp__claude-in-chrome__file_upload`. Do not click Upload, because that opens a native picker you cannot see. Reload and confirm the cover persisted.
7. **Close your tab.**

## What still needs Zaal

- **The edit itself.** This changes a shared design that other people can see. Run it only on his word for that edition.
- **Chrome's download prompt.** On the first run Canva reported Completed, but nothing landed until Zaal accepted a prompt and the toast's "click here" link was used. The file arrived as `download.png`, not `ZABAL Daily Designs.png`. Allowing downloads for canva.com in Chrome is his setting to change, never this skill's.
- **Reading from Downloads.** `file_upload` refused `~/Downloads/download.png`: "only files this session is allowed to read can be uploaded." The error names the fix, Zaal sharing the file or adding the folder with `/add-dir`. Report it as BLOCKED. Do not route around it with a copy or injected page script.
- **Publishing.** This skill never publishes, schedules or posts.

## Guards

- Daily cover: change only the day number, on only page 1. Award cover: change only the new page you duplicated, never page 1 or page 2. Canva saves edits to the shared design as you go.
- If the tab group has vanished, call `tabs_context_mcp` again. Tab ids do not carry over.
- Do not change sharing from here.

## Creator Award thumbnail (first run: Day 353, 20 Dec 2026, ORD-2472)

The Creator Award cover is a variant of the daily cover. Desktop Paragraph owns
thumbnail production (ZM MAX, 20 Dec). This path uses the **Canva connector**
(`mcp__claude_ai_Canva__*`), not Chrome clicks. It was proven end to end on Day 353.

**The template page.** In ZABAL Daily Designs, page 2 holds the award layout. Page 1 is
the plain daily cover; never edit it for an award. The layout, at 900 x 600:
- **Crop-safe band: keep everything between y 64 and y 536.** Paragraph shows the cover
  wide, roughly 16:9 in the editor and 1.91:1 on link cards, so it trims the top and
  bottom of a 900 x 600 image. The first Day 353 export lost "Year of the" and the
  bottom of the ring (Zaal, 20 Dec). The layout below was re-fitted to this band.
- The background image (navy, geometric artwork, ZABAL wordmark) is used twice, both
  layers scaled to 80% (1279.7 x 852.6) at -189.9,-199. "Year of the" sits at top 92.
  A resize must keep the exact aspect ratio, or Canva refuses it.
- A gold ring (#E8B931 ellipse, 230 px) at 72,300, with the photo in a circular frame
  (214 px) at 80,308.
- The text column starts at left 340:
  - the recipient's name: the ZABAL display font, cream #F5E6C8, 52 px, one line, top 330;
  - the award line, fixed text "ZAO Creator Award" (Zaal, 20 Dec: never changes per edition): Montserrat bold, gold, 30 px, one line, top 394;
  - DAY N: display font, red #E0333D, 46 px, top 428.

**Before you start.** Steps 2 to 5 edit the shared design, so run them only on Zaal's word
for that edition, the same as the daily cover. Nobody else's word is enough. If the Canva
connector is not loaded in this session, stop and report it.

**Steps for the next award**
1. Find the person's official profile picture.
   - For X, open `x.com/<handle>/photo` in Chrome.
   - Read the modal's image src: `[role="dialog"] img` gives a pbs.twimg.com `_400x400` URL.
   - Use only the person's own official picture, and only on Zaal's word for that edition.
2. Import it with `upload-asset-from-url`. On Day 353 the call timed out. The image was
   already in the design (asset MAHeRx_O9Io, added by Zaal), so check `get-assets`
   before you retry.
3. Duplicate page 2 with `duplicate_page`, so page 2 stays the template. Then:
   - `read-design` with `open_transaction` on the new page;
   - `replace_text` the name and the day only (the award line stays "ZAO Creator Award");
   - `update_fill` the circular frame with the new media id.
4. Check every apply before you commit.
   - Text that wraps or runs off the page is a defect: fix it.
   - The warnings you can expect are the full-bleed background, the ring behind the photo,
     and text over the background. Only those justify `commit_despite_warnings`.
   - `text_align` takes `start`, not `left`.
5. Export only that page as PNG, once at 900 x 600 and once at 300 x 200.
   - At 300 px, the name and the day must be readable.
   - Show both exports to Zaal for approval.
   - The export gives a download link, not a file. Getting it into a file this session may
     upload is not proved yet. If the upload refuses it, report BLOCKED.
6. Uploading the approved PNG to the Paragraph draft is step 6 of the daily flow above, and
   still needs Zaal's word. This skill never publishes or posts.

Never write the design's share link or edit URL into this repo (public); refer to the
design by name.
