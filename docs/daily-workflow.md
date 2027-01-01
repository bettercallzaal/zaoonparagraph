# The daily workflow

How one edition goes from an idea to the archive. This is the only place the order of work is written down. Other docs hold detail for one step and point back here. If one of them disagrees with this page, this page wins and the other gets fixed.

Three rules sit above every step:

- Only Zaal publishes, schedules or emails an edition. Agents stop at a draft.
- This repo is public. Private messages, deals, money, member data, keys, and anyone's travel, schedule or employer never go in it. Private research and award drafts stay out of commits.
- Nothing is invented. Every name, number and claim has a source somebody opened that day.

## 1. Idea and draft

Count the day number with a date tool: January 1, 2027 is Day 1. Then follow [how-to-write-tomorrow.md](../drafts/authentic-automation/how-to-write-tomorrow.md) to pick a tip, a proven story, one link and one question, and to write the day file. The format is [templates/authentic-automation.md](../templates/authentic-automation.md). Judgment calls on voice are in [voice-guide.md](voice-guide.md).

If the story has no proof yet, the day is HOLD. It can be saved, but it can't go to Zaal as ready.

## 2. Checks

The scripts read a post, not a day file with its field table. Make one scratch file outside the repo with the title as an H1, the subtitle as `<!-- subtitle: ... -->`, and then the body from the `zm` line to the sign-off. Use it for every check:

```bash
automation/check-voice.sh <scratch.md>
automation/check-links.sh <scratch.md>
```

Fix every FAIL. Then read it aloud, open the story's proof again, and look for anything private. No script does those three.

## 3. Save the draft in Paragraph

Use the official Paragraph MCP. Details and traps are in [mode-c-mcp-playbook.md](mode-c-mcp-playbook.md).

1. Look for an existing draft of the same day with `list-posts`, so no day is made twice.
2. New draft: `create-post` with title, subtitle, slug and body. Leave out status, schedule and newsletter settings. Existing draft: `get-post` first, then send the whole document back with `update-post` `bodyJson`, keeping anything Zaal changed.
3. Read it back with `get-post`, save the result as JSON, and compare:

```bash
python3 automation/check-readback.py <scratch.md> <get-post.json>
python3 automation/editor-url.py <post-id>
```

The read-back script needs a bare `zm` line. For a longer opener, compare the two texts by eye. The second command prints the link Zaal opens, on `app.paragraph.com`.

One session writes to a draft at a time. Paragraph's own chat agent only suggests, and never in the chat of a scheduled post ([why](paragraph-agent-workflow.md)).

## 4. Zaal reviews and publishes

Give Zaal the editor link and anything still unsure, in one message. Zaal sends fixes back in one message, and steps 2 and 3 run again. Zaal adds the cover or approves it, and publishes.

If Zaal schedules it, re-read the post about five minutes before it sends.

## 5. Archive

Once it is live, read the live page, then record it:

```bash
python3 automation/record-edition.py <post-id> --dry-run
python3 automation/record-edition.py <post-id>
automation/status.sh
```

This writes the file in `published/`, the post id, and both tables in `published/README.md`. Commit the record on its own. In the series folder, set the day to `out` with its live link.

## 6. Socials clipboard

Hand Zaal the text to paste. Nothing is posted for them. Start from the Socials part of the day file and check it against the live edition. The order is Firefly, X group chat, Farcaster group chat, Telegram, Discord, LinkedIn, Facebook.

LinkedIn has no link in the body; the link is the first comment. If the X post goes out from Paragraph, set Firefly to Farcaster only, so X doesn't get it twice. The X post, X article and LinkedIn text can also be saved as Paragraph content drafts next to the edition when Zaal wants that.

## When the MCP is down

The scripts `create-draft.sh`, `update-draft.sh` and `archive-issue.sh` are the tested fallback for steps 3 and 5. They need an API key. The commands are in the [README](../README.md), and the [desk](../dashboard/README.md) runs the same scripts from a page. Steps 1, 2, 4 and 6 don't change.

## Formats

| Template | Use |
|---|---|
| `authentic-automation` | The daily, all of 2027 |
| `deep-dive`, `weekly-recap` | Written for 2026. The shape still helps; the lowercase, zero-comma rules inside are out of date |
| `welcome-email`, `x-farcaster` | Not editions |
| `archive/daily-3` | The 2026 daily. Kept for reference |

## Who does what

Zaal decided on January 1, 2027 that Grok Bot owns the individual newsletters. It does steps 1 to 3, and the socials in step 6. Step 4 belongs to Zaal alone. The aim is to have an edition ready and approved the night before. Engineering sessions look after this repo, the checks, the website and the archive. They don't edit an edition's draft unless Zaal asks. This replaces the November 29, 2026 rule that only the Mac session writes to Paragraph ([record](history.md)).

Each edition has one Paragraph draft, and one session writes to it at a time.
