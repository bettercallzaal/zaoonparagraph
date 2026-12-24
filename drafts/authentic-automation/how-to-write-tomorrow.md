# How to write tomorrow's post

Follow these steps in order. You need nothing outside this repo except the Paragraph MCP.

1. **Find the day number.** January 1, 2027 is Day 1. Count from there with a date tool, never from memory. The file name is `days/YYYY-MM-DD-day-NNN.md`.
2. **Check it does not exist.** Look in `days/` and run Paragraph `list-posts` with status draft. Never make the same day twice.
3. **Pick the tip.** Take the top unused tip from the queue in [tips.md](tips.md). It must not appear in the "Used" table. If a teammate's tip is in the queue, credit them only if their entry says they agreed to be named.
4. **Pick the story.** Take a story from [stories.md](stories.md) whose status is `ready` and whose proof link you have opened today. If nothing is ready, ask Zaal for one. Never invent a story, and never tell an ordered fix as finished.
5. **Pick one link.** It should let the reader see more about the tip or the story. Open it (`curl -sL -o /dev/null -w '%{http_code}'`) and use it only if it returns 200.
6. **Write the question.** One sentence a reader can answer in one sentence.
7. **Write the day file** from the fields in any existing day file, using the body shape in [../../templates/authentic-automation.md](../../templates/authentic-automation.md). Read it aloud: about a minute.
8. **Check the voice.** No emojis, no em dashes, no hashtags, no percentages, exact brand spellings. Run `automation/check-voice.sh` on the day file if it helps; the format page wins where they differ.
9. **Make the Paragraph draft.** `create-post` with the title, subtitle and slug `zm-day-N-<short-title>`. Never pass status, scheduledAt or sendNewsletter. If the signature turned into a bullet, read the post with `get-post` and send the body back with the signature as a plain paragraph.
10. **Read it back.** `get-post` again: status must be draft, the text must match, the link must be a real link.
11. **Record it.** Put the editor link (`https://app.paragraph.com/editor/<id>`) in the day file, move the tip to "Used" in tips.md, mark the story `used` in stories.md, add the row to [README.md](README.md).
12. **Hand it to Zaal** with the editor link. He reads it and publishes. You stop at the draft.

If a story's proof is still pending on the day it is drafted, put `HOLD` at the start of the Paragraph title and set the day's status to `HOLD`.
