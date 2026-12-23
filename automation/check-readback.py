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
  each paragraph has the same links, on the same words, pointing the same way
  the document holds no other node or mark (image, divider, button, video, code
  block, line break, bold), because the script cannot compare those
  the post id equals the draft's "paragraph-id:" header line, when the draft has one

The json field may be an object or the string get-post actually returns.
Markdown is used only when json is missing. Embeds are then not checked, so the
result is never a pass.
Exit 0 all passed, 1 a check failed, 2 the check could not run or part of the
read-back is UNKNOWN.
"""
import json, re, sys

ZM = "zm"
# Stands for "this block is a quote" on both sides. Not "> ", which a saved plain
# paragraph can hold as literal text.
QUOTE = "[quote] "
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


def flatten(pairs):
    """(character, href) pairs to text with collapsed whitespace, plus its link spans.

    A span is (start, end, href) in that text, so two links that swap targets, or
    one of two links to the same address going missing, changes the spans.
    """
    chars, targets = [], []
    gap = False
    for char, href in pairs:
        if char.isspace():
            gap = bool(chars)
            continue
        if gap:
            chars.append(" ")
            targets.append(href if targets[-1] == href else None)
            gap = False
        chars.append(char)
        targets.append(href)
    spans = []
    for i, href in enumerate(targets):
        if not href:
            continue
        if spans and spans[-1][1] == i and spans[-1][2] == href:
            spans[-1] = (spans[-1][0], i + 1, href)
        else:
            spans.append((i, i + 1, href))
    return "".join(chars), spans


def shift(spans, by):
    return tuple((start + by, end + by, href) for start, end, href in spans)


def strip_links(text):
    text = re.sub(r"(?m)^\\- ", "- ", text)
    pairs, hrefs, at = [], [], 0
    for match in LINK.finditer(text):
        pairs.extend((char, None) for char in text[at:match.start()])
        pairs.extend((char, match.group(2)) for char in match.group(1))
        hrefs.append(match.group(2))
        at = match.end()
    pairs.extend((char, None) for char in text[at:])
    plain, spans = flatten(pairs)
    return plain, hrefs, spans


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
    blocks, hrefs, links = [], [], []
    for chunk in chunks:
        parts = [part.strip() for part in chunk.splitlines() if part.strip()]
        if not parts:
            continue
        marker = ""
        if parts[0].startswith(">"):
            # One quote block per paragraph inside the quote; a bare ">" separates them.
            marker = QUOTE
            parts = [re.sub(r"^>[ \t]?", "", part).strip() for part in parts]
        for raw in re.split(r"\n{2,}", "\n".join(parts)):
            plain, found_hrefs, spans = strip_links(raw)
            if plain:
                blocks.append(marker + plain)
                hrefs.extend(found_hrefs)
                links.append(shift(spans, len(marker)))
    return blocks, hrefs, links


def saved_blocks(doc):
    blocks, hrefs, links = [], [], []
    # Anything the comparison cannot express: an image, divider, button, video,
    # code block, line break or bold. The draft side cannot produce these, so
    # each one found is a failure instead of something skipped.
    unsupported = []

    def block_text(node):
        pairs = []

        def walk(item):
            if not isinstance(item, dict):
                return
            kind = item.get("type")
            if kind != "text":
                unsupported.append("a %s node" % kind)
            else:
                target = None
                for mark in item.get("marks") or []:
                    name = mark.get("type") if isinstance(mark, dict) else mark
                    href = (mark.get("attrs") or {}).get("href") if name == "link" else None
                    if href:
                        target = href
                        hrefs.append(href)
                    else:
                        unsupported.append("a %s mark on %r" % (name, clip(item.get("text"))))
                pairs.extend((char, target) for char in item.get("text") or "")
            for child in item.get("content") or []:
                walk(child)

        for child in node.get("content") or []:
            walk(child)
        return flatten(pairs)

    def add(prefix, node):
        text, spans = block_text(node)
        if text:
            blocks.append(prefix + text)
            links.append(shift(spans, len(prefix)))
        return text

    # Headings and list items read back with the markdown marker the draft file uses
    # ("## ", "- ", "1. "), so a file written with headings or a list can match.
    def take(node, marker=""):
        kind = node.get("type")
        if kind == "heading":
            level = (node.get("attrs") or {}).get("level") or 2
            add(marker + "#" * int(level) + " ", node)
            return
        if kind == "paragraph":
            if add(marker, node):
                if marker.replace(QUOTE, ""):
                    LISTED.append(len(blocks) - 1)
            return
        if kind in ("bulletList", "orderedList"):
            start = (node.get("attrs") or {}).get("start") or 1
            for n, item in enumerate(node.get("content") or []):
                if isinstance(item, dict):
                    mark = "- " if kind == "bulletList" else "%d. " % (int(start) + n)
                    if item.get("type") != "listItem":
                        unsupported.append("a %s node" % item.get("type"))
                    for child in item.get("content") or []:
                        if isinstance(child, dict):
                            take(child, marker + mark)
            return
        if kind == "blockquote":
            for child in node.get("content") or []:
                if isinstance(child, dict):
                    take(child, marker + QUOTE)
            return
        unsupported.append("a %s node" % kind)
        for child in node.get("content") or []:
            if isinstance(child, dict):
                take(child, marker)

    LISTED = []
    for node in doc.get("content") or []:
        if isinstance(node, dict):
            take(node)
    saved_blocks.listed = LISTED
    return blocks, hrefs, links, unsupported


def load_post(data):
    if not isinstance(data, dict):
        raise CannotRun("the read-back is not a JSON object")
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
    document = post.get("json")
    if isinstance(document, dict):
        return saved_blocks(document) + ("json",)
    markdown = post.get("markdown") or ""
    if markdown.strip():
        blocks, hrefs, links = blocks_from_markdown(markdown, require_zm=False)
        return blocks, hrefs, links, [], "markdown"
    raise CannotRun("the read-back has no json and no markdown")


def anchors(block, spans):
    return ", ".join("[%s](%s)" % (block[start:end], href) for start, end, href in spans) or "(none)"


def check(draft_text, post, expect="draft"):
    fails, unknown = [], []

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
    want, want_hrefs, want_links = blocks_from_markdown(draft_text, require_zm=True)
    if not want:
        raise CannotRun("the draft body is empty")
    got, got_hrefs, got_links, unsupported, source = saved_body(post)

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
    if source == "markdown":
        unknown.append("no json on the read-back, so embeds and buttons were not compared")
        print("UNKNOWN  " + unknown[-1])

    listed = getattr(saved_blocks, "listed", []) if source == "json" else []
    signed = [i for i, block in enumerate(got) if block.startswith("- BetterCallZaal")]
    if signed:
        as_list = signed[-1] in listed
        line(not as_list, "signature is a plain paragraph" if not as_list
             else "signature was saved as a bullet list item, not a paragraph")
    for found in unsupported:
        line(False, "saved document has %s, which this script cannot compare" % found)
    if want == got:
        line(True, "body: %d paragraph(s) match the %s" % (len(want), source))
        for i, (left, right) in enumerate(zip(want_links, got_links)):
            if left != right:
                line(False, "body paragraph %d links: draft %s saved %s"
                     % (i + 1, anchors(want[i], left), anchors(got[i], right)))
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
    return fails, unknown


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
        fails, unknown = check(draft, post, expect)
    except CannotRun as exc:
        cannot(str(exc))
    if fails:
        print("\nFAILED: %d check(s). Nothing was written. Read get-post again and update the same draft." % len(fails))
        return 1
    if unknown:
        print("\nNOT VERIFIED: nothing failed, but part of the read-back is UNKNOWN. This is not a pass.")
        return 2
    print("\nAll checks passed. The saved draft matches this file.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
