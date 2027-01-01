# Daily newsletter pipeline plan

> The order of work, from idea to archive, is in [daily-workflow.md](daily-workflow.md). This is the November plan, kept as research; its procedure is superseded.

Status: plan only, written 2026-11-29. No Paragraph settings or content were changed.

## Recommendation

Use the official hosted Paragraph MCP as the only write path for long-form newsletter drafts. Keep the existing local Markdown and checks as the fact preparation and preflight layer. Use Paragraph's chat agent only to suggest edits in a separate conversation, never as the writer or as the source of truth. Use the browser editor for visual review and Zaal's final publish action.

This recommendation is INFERRED from the repository's established MCP shipping flow, the Day 230 worked example, the current official MCP support for post reads and writes, and the fact that the existing API-key scripts have not been the shipping path. The hosted MCP is at `https://mcp.paragraph.com/mcp` and connects through a browser sign-in. It supports long-form post tools as well as content and schedule tools, so the process must explicitly use only draft and readback operations. [Paragraph MCP server](https://docs.paragraph.com/developers/mcp) [Paragraph agent setup](https://docs.paragraph.com/developers/agent-setup)

## Repository review

| Part | What it does | What is stale or needs care |
|---|---|---|
| `README.md` | Repo overview, setup and commands, voice rules, archive status, fallback API workflow, and the rationale for MCP as the live path. | Its status snapshot is dated 2026-08-25 and says the last editions were Days 205 to 236 and that `drafts/` is empty. The checked-in archive now reaches Day 307, old event drafts remain, and the [public API's newest-post listing](https://public.api.paragraph.com/api/v1/publications/DB7iU1HMVzTT9bI4ec6X/posts?limit=5) returned Day 333 first on this review. The fallback instructions remain useful, but their description as the future workflow is stale. |
| `CLAUDE.md` | Agent charter, ownership boundaries, voice rules, repo map, and the decision that MCP is the shipping path while API scripts remain fallback. | The flow decision still matches this plan. Its surrounding account and work status is a snapshot, not a live measurement. Keep it aligned when the pipeline is next adopted. |
| `docs/amalgam-map.md` | Maps the newsletter systems and records the repo's role and flow decision. | Its next-build list is a 2026-08-18 snapshot. Some items, including the socials tool and the site work, have since been implemented or superseded. Recheck before treating the list as current priorities. |
| `docs/blog-thezao-com-plan-2026-11-09.md` | Historical decision record for the custom blog setup, including what was selected and verified. | The proposal and open-question sections predate the appended outcome. Read the outcome, not the original open choices, as current state. |
| `docs/case-study-day230.md` | Historical, concrete MCP build and readback example for a rich issue. | The instance is from 2026-08-18. Its tested editor details are useful history, not proof that the current MCP interface or Paragraph behavior is unchanged. |
| `docs/craft-research.md` | Long-form craft notes and an announcement skeleton. | It promotes lowercase, zero-comma prose and bullet lists in places. Those conflict with the current `CLAUDE.md` rule for prose and the recent-style default in `automation/check-voice.sh`. Its worked example also contains event-specific claims and historical craft metrics. Do not use it as the daily voice authority without review. |
| `docs/mode-c-mcp-playbook.md` | MCP operating notes for reading and editing Tiptap JSON, verifying writes, handling images and embeds, and avoiding chat-input traps. | Strong historical playbook, but dated 2026-08-18 and based on one production case. Confirm tool names, arguments, and image handling against today's connected server. Its core read, edit, readback discipline remains applicable. |
| `docs/paragraph-agent-workflow.md` | Records hazards from using Paragraph's built-in chat agent, including an incident where a request modified a scheduled article. | Treat the incident as a warning and the suggestions-only policy as this plan's guardrail. Editor behavior claims from 2026-10-27 may have changed. |
| `docs/paragraph-best-practices-2026-10-31.md` | Snapshot research on account settings, analytics, agent permissions, and content cleanup. | It contains dated live counts, settings, and plan terminology. It also says archiving is untested. Treat every live-state statement as expired until re-read. |
| `docs/paragraph-node-catalogue.md` | Catalogue of Tiptap structures observed across other publications and structures used in a ZAO issue. | Field study from 2026-08-18. It is observational, not a current schema guarantee. Use the current publication's readback and editor behavior to validate nodes. |
| `docs/paragraph-platform-surfaces.md` | Research snapshot comparing CLI, REST API, content drafts, and connected channels. | Its 2026-10-29 inventory is overtaken by the current official MCP and API docs. In particular, it should be refreshed before relying on endpoint details or the exact set of MCP operations. |
| `docs/paragraph-settings-review-2026-11-01.md` | Read-only settings review with recommendations and a list of stale drafts/socials. | It reports a point-in-time account snapshot and explicitly leaves several app-only settings unread. Do not treat its recommendations as completed changes or its counts as current. |
| `docs/socials-pipeline-plan-2026-11-01.md` | Plan for converting a published issue into channel-specific social drafts and manual posts. | It is a plan, not proof every step shipped. `automation/build-socials.py`, `stage-socials.py`, and dated JSON specs now exist, so reconcile the plan with those implementations. It is adjacent to, not part of, the daily long-form draft flow. |
| `docs/voice-guide.md` | Durable log of specific voice corrections and standing judgments. | It is intentionally narrow and still useful. The live capture path and the external template it cites are outside this repo, so the current source of any new voice ruling must be checked. |
| `automation/` | API-key fallback integration, creation and update of drafts, guarded publish/schedule operations, record keeping, voice/link/fact checks, analytics, thumbnail helpers, social drafting, and their test scripts. | `automation/README.md` is empty. `analytics.sh` and `repos.txt` contain machine-specific checkout assumptions. `create-draft.sh` explicitly creates an API draft, but `update-draft.sh` cannot prove status after writing. `publish-post.sh` can publish or schedule and must stay out of this pipeline. Social specs and tracked IDs end at early November and are not a current daily queue. |
| `drafts/` | Markdown work in progress, past event copy, social copy/specs, media, and archived duplicates. | Most dated content is from September or October and the event series is over. The Day 305 draft is from 2026-11-01; social specifications extend through 2026-11-10. These are not evidence of today's open Paragraph draft. Review before reuse. |
| `drafts/archive/` | Triaged July drafts and duplicate Paragraph drafts retained with their reasons or IDs. | Historical record only. The duplicate subfolder and triage note are not a publish queue. |
| `templates/` | Daily-3, deep-dive, and weekly recap Markdown scaffolds. | All three still encode lowercase, zero-comma voice constraints that predate the current default. Use their structural prompts only; adapt prose rules to the current charter and run the current checker. |
| `api/` | Vercel handlers and shared renderer for the public blog archive and individual Paragraph-backed articles. | This is a reader-facing site path, not a draft or publishing integration. It reads public content and does not supply an authenticated writing workflow. |
| `scripts/` | Vercel build-skip logic and an isolated test harness for deciding whether repo changes need a site build. | Separate from daily drafting. It tests deploy filtering, not Paragraph writes or content correctness. |
| `published/` | Local copies and an index of published editions, used as the archive and local evidence. | Checked-in files end at Day 307 dated 2026-11-03. A public API read returned five newest items with Day 333 first. The archive and `automation/post-ids.json` therefore need a live reconciliation before anyone uses local state as the latest-edition authority. This is a measured mismatch, not proof about what is missing from Paragraph. |

### Important implementation details

- `automation/check-voice.sh` defaults to the recent daily style. `--strict` checks the older zero-comma style. It rejects em dashes, en dashes, emoji/decorative symbols, daily exclamation marks, bad opener/signature, and applies a soft word-count band.
- `automation/check-links.sh` checks Markdown links and can be run on one file. It does not scan the docs' bare URLs.
- `automation/create-draft.sh` reads `PARAGRAPH_API_KEY` from the environment or repo `.env`, checks voice and links, posts markdown with `status: draft` and `sendNewsletter: false`, and stores an ID. It is a safe fallback when its write succeeds, but the current public post API defaults to published if `status` is omitted. Always specify draft status explicitly. [Create a new post](https://docs.paragraph.com/developers/api-reference/posts/create-a-new-post)
- `automation/update-draft.sh` is limited to a known draft ID and reports the API's success flag, but its own header says the response has no status field. A separate readback is required.
- `automation/record-edition.py` records an already-published post in `published/`, `post-ids.json`, and the archive index. It is post-publish reconciliation, not draft creation.
- `automation/status.sh` compares a public API listing against local tracking. It is the intended drift check, but its summary is based on a limited latest-post list and should be run and inspected, not treated as a general complete audit without checking pagination.
- `automation/build-socials.py` can read the live article, validate social facts, and write short-form drafts when explicitly asked. `automation/stage-socials.py` is a separate staging path. Neither is needed to save the long-form daily draft.
- `api/_blog.js`, `api/editions.js`, and `api/post.js` read public Paragraph post data and render the blog. `scripts/vercel-ignore.sh` only decides whether a Vercel build is needed; `scripts/test-vercel-ignore.sh` checks that behavior.

## Current Paragraph paths

| Path | What it does | Assessment for the daily newsletter |
|---|---|---|
| Official hosted Paragraph MCP | Authenticates through Paragraph's browser approval flow and exposes read/write tools for posts, short-form content, buckets, and other publication features. | Recommended. It matches the repo's established MCP workflow and supports a structured read, draft write, and readback loop without keeping an API key in this repo. The server can also publish or schedule, so the lane must not invoke those tools. [MCP server](https://docs.paragraph.com/developers/mcp) [Agent setup](https://docs.paragraph.com/developers/agent-setup) |
| Repo draft scripts with API key | `create-draft.sh` creates an article draft through the REST API; `update-draft.sh` edits an existing post. | Keep as fallback for a deliberate terminal workflow. It has local checks and ID tracking, but depends on key setup and its update path needs readback. The REST API's create-post endpoint defaults to published, so every call must set draft explicitly. [Create a new post](https://docs.paragraph.com/developers/api-reference/posts/create-a-new-post) |
| Paragraph chat agent | Can receive requests and suggestions through the Paragraph chat surface. Current MCP docs distinguish chat from content and schedule tools, and say chat itself cannot publish, schedule, or send. | Suggestions only, detached from a target post. The repo documents an incident in which chat changed a scheduled article body. This restriction is an operating rule inferred from that failure. The hosted browser-sign-in MCP connection does not expose the chat toolset according to the current docs. [MCP server](https://docs.paragraph.com/developers/mcp) |
| Browser editor | Human-visible editing and preview in Paragraph. | Keep as the visual review and Zaal publish surface. It is a poor primary editing path for an agent because formatting and UI state need repeated inspection. This assessment is INFERRED from the repo's recorded paste, focus, and stale-chat-panel failures in `docs/mode-c-mcp-playbook.md`. |

The current official docs distinguish long-form posts from short-form Content drafts. A long-form post can be created with Markdown or Tiptap `bodyJson`; status defaults to published, and newsletter sending is a separate `sendNewsletter` option. Short-form Content API drafts are stored as drafts and can be grouped with the source post using a bucket. The plan needs only the long-form post path. [Create a new post](https://docs.paragraph.com/developers/api-reference/posts/create-a-new-post) [Drafted content](https://docs.paragraph.com/developers/content) [Create a draft](https://docs.paragraph.com/developers/api-reference/content/create-a-draft)

Plan and credit details change. Current docs say Starter is no longer offered, that existing Starter accounts retain their plan, and that writing and publishing directly does not consume agent credits. This plan does not assume which plan the publication currently has and does not recommend a plan change. [Plans and credits](https://docs.paragraph.com/account/plans-and-credits)

## Daily procedure: verified facts to saved draft

| Step | Owner | Action and proof |
|---|---|---|
| 1. Confirm the issue slot | Newsletter lane | Read the newest live Paragraph post and local `published/` index. Reconcile the mismatch first. Confirm whether a daily is due and which day number is next from the actual sequence; do not infer it from a stale filename. |
| 2. Gather source facts | Newsletter lane, with domain owners for facts outside its lane | Collect only shipped work and primary-source receipts for the day, such as merged PRs, official project updates, or direct measurements. For every number, date, name, quote, and URL, keep the source beside the working notes. Use `automation/collect-wins.sh` only after refreshing `automation/repos.txt` paths and confirming it sees the intended repositories. Anything unavailable is omitted or labelled as a question for Zaal, never filled by guess. |
| 3. Select one throughline | Newsletter lane | Choose up to three connected wins for a daily-3 issue. If one event deserves a full issue, use the deep-dive shape. Do not force a post when there is no verified news. |
| 4. Draft locally | Newsletter lane | Start from the relevant template for structure, but follow the current recent-style voice in `CLAUDE.md` and `automation/check-voice.sh`, not the template's stale lowercase rules. Use prose, concrete receipts, links, and one signoff. Keep source notes in a local HTML comment so they do not become post copy. |
| 5. Run mechanical checks | Newsletter lane | Run `automation/check-voice.sh drafts/<file>` and `automation/check-links.sh drafts/<file>`. Resolve every failure. Manually verify the prose, all claims against source receipts, current issue number/date, and that the body contains no placeholders, em dashes, en dashes, or emoji. The mechanical gates do not establish factual accuracy. |
| 6. Read current Paragraph state | Newsletter lane through MCP | Use the official MCP to read the latest post and search drafts for an existing version of this issue. Avoid duplicate creation. If continuing an existing draft, read its current Tiptap document first and preserve edits since the last read. |
| 7. Save the draft | Newsletter lane through MCP | Create a new long-form post with explicit draft status, `sendNewsletter: false`, title, subtitle, and body. For a rich document, use `bodyJson`; for plain prose, Markdown is sufficient. Do not call a publish, schedule, or send operation. |
| 8. Verify the saved result | Newsletter lane through MCP, then browser preview | Re-read the post by ID. Compare title, subtitle, body, links, cover, and status against the approved local draft. Confirm it is still a draft and the email option was not enabled. Open the editor preview to catch rendered formatting issues, especially headings, links, images, and the literal-hyphen signoff. Correct the local source and update the same known draft, then read it back again. |
| 9. Hand off to Zaal | Newsletter lane | Provide the draft link, post ID, source notes, check results, and any unresolved uncertainty. Zaal reviews the issue and publishes it himself in Paragraph. His publish action is the only path that sends it to readers. |
| 10. Reconcile after publication | Newsletter lane after Zaal publishes | Read the live article back, then run `automation/record-edition.py <post-id>` and update the repository record in its own change. Run `automation/status.sh` and inspect its output for drift. Do not mark the archive current based only on a successful API response. |

## One-time setup by Zaal

1. Add the official Paragraph MCP server to Codex with `codex mcp add paragraph --url https://mcp.paragraph.com/mcp`, then complete the browser sign-in and approve the intended publication. The official setup guide gives this flow and notes that the agent may need a restart before tools appear. [Agent setup](https://docs.paragraph.com/developers/agent-setup)
2. Restart Codex if needed, then have the lane make the documented read-only `get-me` call and report the returned publication identity. Do not begin a write until that read confirms the intended publication. [Agent setup](https://docs.paragraph.com/developers/agent-setup)
3. No API key or `.env` is required for this hosted OAuth path. Keep the API-key scripts available as fallback, with the key injected securely only if Zaal separately chooses that route. [MCP server](https://docs.paragraph.com/developers/mcp) [Agent setup](https://docs.paragraph.com/developers/agent-setup)
4. Confirm the current Paragraph plan and any email-send allowance in the app, without changing the plan. The docs say newsletter email allowances depend on workspace plan and audience size. [Plans and credits](https://docs.paragraph.com/account/plans-and-credits)

## Boundaries and open verification

- This plan ends at a verified saved draft for Zaal to publish. The newsletter lane does not publish, schedule, send a test email, modify account settings, or enable agent automations.
- Draft creation is a write but is reversible. Publication and email delivery are external actions and stay with Zaal.
- The official MCP tool availability and the intended publication account were not connected or tested in this session. The one-time setup and `get-me` check are therefore prerequisites, not completed work.
- The checked-in local archive and the public listing disagree. The next pipeline run should reconcile pages after the newest item with Paragraph's public listing before claiming local history is complete.
- Current browser-editor behavior, the live account plan, email eligibility, and the exact current Tiptap rendering were not verified in this task.

## Sources checked on 2026-11-29

- Paragraph MCP server: https://docs.paragraph.com/developers/mcp
- Paragraph agent setup: https://docs.paragraph.com/developers/agent-setup
- Paragraph create post API: https://docs.paragraph.com/developers/api-reference/posts/create-a-new-post
- Paragraph create Content draft API: https://docs.paragraph.com/developers/api-reference/content/create-a-draft
- Paragraph drafted content: https://docs.paragraph.com/developers/content
- Paragraph plans and credits: https://docs.paragraph.com/account/plans-and-credits
- Public latest posts read: https://public.api.paragraph.com/api/v1/publications/DB7iU1HMVzTT9bI4ec6X/posts?limit=5
