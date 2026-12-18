#!/usr/bin/env python3
"""Compare a saved Paragraph draft to the file that was meant to be saved.

    python3 automation/check-readback.py <draft.md> <get-post.json> [--expect draft|published]

The second file is a get-post result, the post object or {"post": {...}}.
The script never calls Paragraph. A save can report success and leave the
previous body in place: update-post ignores a body that was not sent as
bodyJson, and update-draft.sh's response has no status and no body. Day 349
is the case this is for. On 2026-12-16 that draft was still status draft
(id gzTAyN6mQ2tLvSPRHgcm) and this repo had no source file to compare, so
nothing here could have caught a stale save.

What a pass means:
  status is still the expected one (draft, unless --expect published)
  scheduledAt is unset and sendNewsletter is not true
  title matches the draft's H1
  subtitle matches the draft's subtitle comment
  each paragraph from the zm line matches the saved Tiptap text, in order
  every markdown href in the draft is a link mark in that document
  no link mark in that document is missing from the draft
  the post id equals the draft's "paragraph-id:" header line, when the draft has one

The json field may be an object or the string get-post actually returns.
It must be a Tiptap document. A read-back without one (json missing, null, a
list, or markdown only) cannot run: markdown is lossy and drops embeds and links,
so it is never compared. An error envelope ("error" or "isError") cannot run.
Exit 0 all passed, 1 a check failed, 2 the check could not run. Exit 2 is never a pass.
"""
import json, re, sys

ZM = "zm"
LINK = re.compile(r"\[([^\]]*)\]\(([^)\s]+)\)")


class CannotRun(Exception):
    pass


def cannot(msg):
    print("CANNOT RUN: " + msg, file=sys.stderr)
    sys.exit(2)


def clip(text):
    if text is None:
        return "(none)"
    text = text.replace("\n", " ")
    return text if len(text) <= 160 else text[:157] + "..."


def norm(text):
    return re.sub(r"\s+", " ", text or "").strip()


def strip_links(text):
    hrefs = []

    def repl(match):
        hrefs.append(match.group(2))
        return match.group(1)

    plain = LINK.sub(repl, text)
    plain = re.sub(r"(?m)^\\- ", "- ", plain)
    return norm(plain), hrefs


def extract_subtitle(text):
    comments = "\n".join(re.findall(r"<!--(.*?)-->", text, re.S))
    found = re.search(r"(?im)^[ \t]*subtitle[ \t]*:[ \t]*(.+)$", comments)
    if found:
        return found.group(1).strip()
    found = re.search(r"SUBTITLE \(Paragraph field[^)]*\)\s*:?\s*([^\n]*)", comments)
    if not found:
        return ""
    line = found.group(1).strip()
    if line:
        return line
    for part in comments[found.end():].splitlines():
        part = part.strip()
        if part:
            return part
    return ""


def extract_field(text, name):
    """A "name: value" line inside the draft's header comment, or ""."""
    comments = "\n".join(re.findall(r"<!--(.*?)-->", text, re.S))
    found = re.search(r"(?im)^[ \t]*" + re.escape(name) + r"[ \t]*:[ \t]*(\S+)[ \t]*$", comments)
    return found.group(1).strip() if found else ""


def extract_title(text):
    found = re.search(r"(?m)^# (.+)$", text)
    return found.group(1).strip() if found else ""


def blocks_from_markdown(text, require_zm):
    body = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    lines = body.splitlines()
    start = 0
    found = False
    for i, line in enumerate(lines):
        if line.strip() == ZM:
            start = i
            found = True
            break
    if require_zm and not found:
        raise CannotRun("the draft has no zm opener, so the body cannot be located")
    if found:
        lines = lines[start:]
    chunks = re.split(r"\n\s*\n", "\n".join(lines))
    blocks, hrefs = [], []
    for chunk in chunks:
        lines_in = [part.strip() for part in chunk.splitlines() if part.strip()]
        if not lines_in:
            continue
        # A quote block ("> " on every line) reads back as one blockquote node, so it is
        # compared as "> " plus its joined text, the same marker saved_blocks gives it.
        if all(part.startswith(">") for part in lines_in):
            inner = [re.sub(r"^>\s?", "", part) for part in lines_in]
            raw = "> " + " ".join(part for part in inner if part.strip())
        else:
            raw = " ".join(lines_in)
        plain, found_hrefs = strip_links(raw)
        if plain:
            blocks.append(plain)
            hrefs.extend(found_hrefs)
    return blocks, hrefs


def saved_blocks(doc):
    blocks, hrefs = [], []

    def block_text(node):
        parts = []

        def walk(item):
            if not isinstance(item, dict):
                return
            if item.get("type") == "text":
                parts.append(item.get("text") or "")
                for mark in item.get("marks") or []:
                    if isinstance(mark, dict) and mark.get("type") == "link":
                        href = (mark.get("attrs") or {}).get("href")
                        if href:
                            hrefs.append(href)
            for child in item.get("content") or []:
                walk(child)

        walk(node)
        return norm("".join(parts))

    # Headings, list items and quote blocks read back with the markdown marker the draft
    # file uses ("## ", "- ", "1. ", "> "), so a file written with them can match.
    def take(node, marker=""):
        kind = node.get("type")
        if kind == "heading":
            text = block_text(node)
            if text:
                level = (node.get("attrs") or {}).get("level") or 2
                blocks.append("#" * int(level) + " " + text)
            return
        if kind == "paragraph":
            text = block_text(node)
            if text:
                blocks.append(marker + text)
                if marker:
                    LISTED.append(len(blocks) - 1)
            return
        if kind == "blockquote":
            # Without this, the inner paragraphs read back as plain text, so a quote and a
            # plain paragraph compared equal (false pass) and a correct quote failed.
            parts = [block_text(child) for child in node.get("content") or [] if isinstance(child, dict)]
            text = norm(" ".join(part for part in parts if part))
            if text:
                blocks.append("> " + text)
            return
        if kind in ("bulletList", "orderedList"):
            start = (node.get("attrs") or {}).get("start") or 1
            for n, item in enumerate(node.get("content") or []):
                if isinstance(item, dict):
                    mark = "- " if kind == "bulletList" else "%d. " % (int(start) + n)
                    for child in item.get("content") or []:
                        if isinstance(child, dict):
                            take(child, mark)
            return
        for child in node.get("content") or []:
            if isinstance(child, dict):
                take(child, marker)

    LISTED = []
    for node in doc.get("content") or []:
        if isinstance(node, dict):
            take(node)
    saved_blocks.listed = LISTED
    return blocks, hrefs


def is_error(item):
    return isinstance(item, dict) and (item.get("isError") or item.get("error"))


def load_post(data):
    if not isinstance(data, dict):
        raise CannotRun("the read-back is not a JSON object")
    if is_error(data) or is_error(data.get("post")):
        raise CannotRun("the read-back is an error response, not a saved post")
    post = data.get("post") if isinstance(data.get("post"), dict) and "title" not in data else data
    if not isinstance(post, dict):
        raise CannotRun("the read-back has no post")
    raw = post.get("json")
    if isinstance(raw, str) and raw.strip():
        try:
            post = dict(post)
            post["json"] = json.loads(raw)
        except ValueError:
            raise CannotRun("the json field is not a Tiptap document")
    return post


def saved_body(post):
    # Only the Tiptap document counts. The markdown fallback used to print UNKNOWN and
    # still exit 0, and it cut everything before zm, so stale text there was never seen.
    document = post.get("json")
    if isinstance(document, dict) and document.get("type") == "doc":
        blocks, hrefs = saved_blocks(document)
        return blocks, hrefs, "json"
    raise CannotRun("the read-back has no Tiptap json document (read get-post with includeContent)")


def check(draft_text, post, expect="draft"):
    fails = []

    def line(ok, text):
        print("%s  %s" % ("PASS" if ok else "FAIL", text))
        if not ok:
            fails.append(text)

    title = extract_title(draft_text)
    if not title:
        raise CannotRun("the draft has no H1 title")
    subtitle = extract_subtitle(draft_text)
    if not subtitle:
        raise CannotRun("the draft has no subtitle comment, so the subtitle cannot be checked")
    want, want_hrefs = blocks_from_markdown(draft_text, require_zm=True)
    if not want:
        raise CannotRun("the draft body is empty")
    got, got_hrefs, source = saved_body(post)

    status = post.get("status")
    line(status == expect, "status is %s, expected %s" % (status, expect))
    when = post.get("scheduledAt")
    line(not when, "not scheduled" if not when else "scheduledAt is set (%s)" % when)
    send = post.get("sendNewsletter")
    sending = send in (True, "true", "1", 1)
    line(not sending, "sendNewsletter is not on" if not sending else "sendNewsletter is true")
    saved_title = (post.get("title") or "").strip()
    line(saved_title == title, "title matches the H1" if saved_title == title
         else "title is %r, draft H1 is %r" % (clip(saved_title), clip(title)))
    saved_subtitle = (post.get("subtitle") or "").strip()
    line(saved_subtitle == subtitle, "subtitle matches the draft comment" if saved_subtitle == subtitle
         else "subtitle is %r, draft comment is %r" % (clip(saved_subtitle), clip(subtitle)))
    listed = getattr(saved_blocks, "listed", [])
    signed = [i for i, block in enumerate(got) if block.startswith("- BetterCallZaal")]
    if signed:
        as_list = signed[-1] in listed
        line(not as_list, "signature is a plain paragraph" if not as_list
             else "signature was saved as a bullet list item, not a paragraph")
    if want == got:
        line(True, "body: %d paragraph(s) match the %s" % (len(want), source))
    else:
        line(False, "body: draft has %d paragraph(s), saved %s has %d" % (len(want), source, len(got)))
        for i in range(max(len(want), len(got))):
            left = want[i] if i < len(want) else None
            right = got[i] if i < len(got) else None
            if left != right:
                line(False, "body paragraph %d: draft %r saved %r" % (i + 1, clip(left), clip(right)))
                break
    missing = [href for href in want_hrefs if href not in got_hrefs]
    if not want_hrefs:
        line(True, "links: the draft body has no markdown links")
    else:
        detail = "" if not missing else ": missing " + ", ".join(missing)
        line(not missing, "links: %d href(s) from the draft are in the saved document%s" % (len(want_hrefs), detail))
    # The other direction: a link in the saved document that the approved file does not
    # carry, such as one left over from an earlier save or added in the app.
    extra = sorted(set(href for href in got_hrefs if href not in want_hrefs))
    line(not extra, "links: no saved href is missing from the draft" if not extra
         else "links: saved document has href(s) the draft does not: " + ", ".join(extra))
    want_id = extract_field(draft_text, "paragraph-id")
    if want_id:
        saved_id = (post.get("id") or "").strip()
        line(saved_id == want_id, "post id matches the draft's paragraph-id" if saved_id == want_id
             else "post id is %r, the draft's paragraph-id is %r: wrong edition" % (saved_id, want_id))
    return fails


def main(argv):
    args = list(argv[1:])
    expect = "draft"
    if "--expect" in args:
        at = args.index("--expect")
        if at + 1 >= len(args):
            cannot("usage: check-readback.py <draft.md> <get-post.json> [--expect draft|published]")
        expect = args[at + 1]
        del args[at:at + 2]
    if expect not in ("draft", "published"):
        cannot("--expect must be draft or published")
    if len(args) != 2:
        cannot("usage: check-readback.py <draft.md> <get-post.json> [--expect draft|published]")
    try:
        draft = open(args[0], encoding="utf-8").read()
    except OSError as exc:
        cannot("cannot read %s: %s" % (args[0], exc))
    try:
        payload = json.load(open(args[1], encoding="utf-8"))
    except OSError as exc:
        cannot("cannot read %s: %s" % (args[1], exc))
    except ValueError as exc:
        cannot("the read-back is not JSON: %s" % exc)
    try:
        post = load_post(payload)
        fails = check(draft, post, expect)
    except CannotRun as exc:
        cannot(str(exc))
    if fails:
        print("\nFAILED: %d check(s). Nothing was written. Read get-post again and update the same draft." % len(fails))
        return 1
    print("\nAll checks passed. The saved draft matches this file.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
