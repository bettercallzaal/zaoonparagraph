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
  each block from the zm line matches the saved Tiptap document, in order, by
  kind (paragraph, heading level, bullet or numbered item, quote, divider) and text
  every markdown href in the draft is a link mark in that document
  no link mark in that document is missing from the draft, except a link whose
  target is its own text (the editor adds one to a bare web or email address)
  each paragraph has the same links, on the same words, pointing the same way
  each paragraph is bold on the same words
  the saved document holds no other node or mark (image, button, video, code
  block, line break, italic); the script cannot compare those, so they are UNKNOWN
  the post id equals the draft's "paragraph-id:" header line, when the draft has one

The json field may be an object or the string get-post actually returns.
Markdown is used only when json is missing. Embeds are then not checked, so the
result is never a pass.
A draft line that is only a web address, saved as an embed, cannot be compared.
A draft line the script cannot read (image, table, code, italic, HTML, nested
list, a paragraph-id line in another shape) stops the run.
Exit 0 all passed, 1 a check failed, 2 the check could not run or part of the
read-back is UNKNOWN.
"""
import json, re, string, sys

ZM = "zm"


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


# A block is (kind, text, link spans, bold spans). The kind comes from structure
# ("heading 2", "bullet item", "quote > paragraph"), never from a text prefix, so a
# heading saved as the literal text "## News" is not a heading.
LINK = re.compile(r"\[((?:[^\[\]]|\\.)*)\]\(((?:[^()\s]|\([^()\s]*\))+)\)")
BARE_URL = re.compile(r"https?://(?:[^\s<>()\[\]*]|\([^\s<>()]*\))+")
RULE = re.compile(r"^(?:(?:-[ \t]*){3,}|(?:\*[ \t]*){3,}|(?:_[ \t]*){3,})$")
HEADING = re.compile(r"^(#{1,6})[ \t]+(.*?)(?:[ \t]+#+)?$")
BULLET = re.compile(r"^[-*+][ \t]+(.*)$")
ORDERED = re.compile(r"^(\d{1,9})[.)][ \t]+(.*)$")
# The sign-off is written "- BetterCallZaal ..." and is a paragraph, not a list.
SIGNATURE = re.compile(r"^-[ \t]+BetterCallZaal\b")
# A draft paragraph that is nothing but a web address, and the node types Paragraph
# turns such a line into. EMBED marks where one sits among the saved blocks.
ADDRESS = re.compile(r"^(?:https?://\S+|[\w-]+(?:\.[\w-]+)*\.[A-Za-z]{2,}(?:/\S*)?)$")
EMBEDS = ("twitter", "youtube", "embedly", "paragraphEmbed")
EMBED = "embed"
UNREADABLE_LINE = (
    (re.compile(r"^(```|~~~)"), "a code fence"),
    (re.compile(r"^\|"), "a table"),
    (re.compile(r"^=+$"), "a setext heading underline"),
    (re.compile(r"^\[[^\]]*\]:"), "a reference link definition"),
)
UNREADABLE_TEXT = (
    (re.compile(r"!\["), "an image"),
    (re.compile(r"`"), "inline code"),
    (re.compile(r"~~"), "strikethrough"),
    (re.compile(r"<[A-Za-z!/]"), "HTML or an angle-bracket link"),
    (re.compile(r"&(?:#\d+|#[xX][0-9a-fA-F]+|[A-Za-z]+);"), "an HTML entity"),
    (re.compile(r"\*(?=[^\s*])[^*]*(?<=[^\s*])\*"), "italic"),
    (re.compile(r"(?<!\w)_(?=[^\s_])[^_]*(?<=[^\s_])_(?!\w)"), "italic"),
    (re.compile(r"\]\(|\]\["), "a link this script cannot parse"),
)


def spans_of(values):
    spans = []
    for i, value in enumerate(values):
        if not value:
            continue
        if spans and spans[-1][1] == i and spans[-1][2] == value:
            spans[-1] = (spans[-1][0], i + 1, value)
        else:
            spans.append((i, i + 1, value))
    return tuple(spans)


def flatten(triples):
    """(character, href, bold) to text with collapsed whitespace, link spans, bold spans.

    A span is (start, end, value) in that text, so two links that swap targets, or
    one of two links to the same address going missing, changes the spans.
    """
    chars, targets, bolds = [], [], []
    gap = False
    for char, href, bold in triples:
        if char.isspace():
            gap = bool(chars)
            continue
        if gap:
            chars.append(" ")
            targets.append(href if targets[-1] == href else None)
            bolds.append(bold and bolds[-1])
            gap = False
        chars.append(char)
        targets.append(href)
        bolds.append(bold)
    return "".join(chars), spans_of(targets), spans_of(bolds)


def own_text(shown, href):
    """True when href is the address that the linked words themselves spell out."""
    if "." not in shown:
        return False
    if href == shown:
        return True
    if "@" in shown and "/" not in shown:
        return href == "mailto:" + shown
    return href in ("https://" + shown, "http://" + shown)


def pair_embeds(want, got):
    """Take the embed markers out of got, with the address line each one replaced.

    Returns (want, got, hrefs of the lines taken out). An embed that stands where
    no address line was expected takes nothing with it, so other differences show.
    """
    want, kept, taken = list(want), [], []
    for i, block in enumerate(got):
        if block[1] != EMBED:
            kept.append(block)
            continue
        at = len(kept)
        if at >= len(want):
            continue
        kind, text, links, _ = want[at]
        following = next((b for b in got[i + 1:] if b[1] != EMBED), None)
        if (kind == block[0] and ADDRESS.match(text)
                and all(own_text(text[start:end], href) for start, end, href in links)
                and (following is None or following[:2] != (kind, text))):
            taken.extend(href for _, _, href in links)
            del want[at]
    return want, kept, taken


def inline(raw):
    """One block of markdown to (text, link spans, bold spans, hrefs)."""
    out, hrefs, literal, opened = [], [], [], []

    def scan(text, href):
        i = 0
        while i < len(text):
            char = text[i]
            if char == "\\" and i + 1 < len(text) and text[i + 1] in string.punctuation:
                out.append((text[i + 1], href, bool(opened)))
                i += 2
                continue
            link = LINK.match(text, i) if href is None and text[i - 1:i] != "!" else None
            if link:
                hrefs.append(link.group(2))
                scan(link.group(1), link.group(2))
                i = link.end()
                continue
            url = BARE_URL.match(text, i)
            if url:
                out.extend((c, href, bool(opened)) for c in url.group(0))
                literal.append(" ")
                i = url.end()
                continue
            pair = text[i:i + 2]
            if pair in ("**", "__"):
                before, after = text[i - 1:i] or " ", text[i + 2:i + 3] or " "
                inside_word = pair == "__" and before.isalnum() and after.isalnum()
                if opened and opened[-1] == pair and not before.isspace() and not inside_word:
                    opened.pop()
                    i += 2
                    continue
                if not opened and not after.isspace() and not inside_word:
                    opened.append(pair)
                    i += 2
                    continue
                if not inside_word:
                    raise CannotRun("cannot read the bold markers in: %s" % clip(raw))
            out.append((char, href, bool(opened)))
            literal.append(char)
            i += 1

    scan(raw, None)
    if opened:
        raise CannotRun("cannot read the bold markers in: %s" % clip(raw))
    rest = "".join(literal)
    for pattern, what in UNREADABLE_TEXT:
        if pattern.search(rest):
            raise CannotRun("cannot compare %s in: %s" % (what, clip(raw)))
    plain, links, bolds = flatten(out)
    return plain, links, bolds, hrefs


def parse_lines(lines, containers, blocks, hrefs):
    open_lines, open_kind = [], None
    numbers = None  # the next number of the ordered list being read
    in_list = False

    def close():
        nonlocal open_lines, open_kind
        if open_lines:
            if any(part.endswith(("\\", "  ")) for part in open_lines[:-1]):
                raise CannotRun("cannot compare a hard line break in: %s" % clip(open_lines[0]))
            plain, links, bolds, found = inline("\n".join(part.strip() for part in open_lines))
            if plain:
                blocks.append((" > ".join(containers + [open_kind]), plain, links, bolds))
                hrefs.extend(found)
        open_lines, open_kind = [], None

    i = 0
    while i < len(lines):
        raw = lines[i]
        line = raw.strip()
        indented = raw[:1] in (" ", "\t")
        i += 1
        if not line:
            close()
            continue
        item = BULLET.match(line)
        number = ORDERED.match(line)
        heading = HEADING.match(line)
        # Inside a paragraph, only a list starting at 1 can interrupt it.
        if number and open_kind == "paragraph" and number.group(1) != "1":
            number = None
        nested = item or number or heading or (in_list and line.startswith(">"))
        stray = not open_lines and (in_list or raw.startswith(("    ", "\t")))
        if indented and (nested or stray):
            raise CannotRun("cannot read the indented line (nested list or code): %s" % clip(line))
        for pattern, what in UNREADABLE_LINE:
            if pattern.search(line):
                raise CannotRun("cannot compare %s: %s" % (what, clip(line)))
        if RULE.match(line):
            if open_kind == "paragraph" and set(line) <= set("- \t"):
                raise CannotRun("cannot tell a divider from a heading underline: put a blank line before %s" % line)
            close()
            blocks.append((" > ".join(containers + ["divider"]), "", (), ()))
            numbers, in_list = None, False
            continue
        if line.startswith(">"):
            close()
            quoted = [re.sub(r"^>[ \t]?", "", line)]
            while i < len(lines) and lines[i].strip():
                following = lines[i].strip()
                if following.startswith(">"):
                    quoted.append(re.sub(r"^>[ \t]?", "", following))
                elif quoted[-1].strip() and not (RULE.match(following) or HEADING.match(following)
                                                  or BULLET.match(following)):
                    quoted.append(following)
                else:
                    break
                i += 1
            parse_lines(quoted, containers + ["quote"], blocks, hrefs)
            numbers, in_list = None, False
            continue
        if heading:
            close()
            open_lines, open_kind = [heading.group(2)], "heading %d" % len(heading.group(1))
            close()
            numbers, in_list = None, False
            continue
        if SIGNATURE.match(line):
            close()
            open_lines, open_kind = [raw.lstrip()], "paragraph"
            # The dash is part of the text here, not a list marker.
            open_lines[0] = "\\" + open_lines[0]
            numbers, in_list = None, False
            continue
        if item:
            close()
            open_lines, open_kind = [item.group(1)], "bullet item"
            numbers, in_list = None, True
            continue
        if number:
            close()
            current = numbers if numbers is not None else int(number.group(1))
            open_lines, open_kind = [number.group(2)], "numbered item %d" % current
            numbers, in_list = current + 1, True
            continue
        if not open_lines:
            open_kind = "paragraph"
            numbers, in_list = None, False
        open_lines.append(raw.lstrip())
    close()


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


def extract_paragraph_id(text):
    """The "paragraph-id: <id>" line in the header comment, or "" when there is none.

    A line that names the id in any other shape stops the run: skipping it would
    pass a draft saved over the wrong post.
    """
    comments = "\n".join(re.findall(r"<!--(.*?)-->", text, re.S))
    header = re.split(r"(?m)^[ \t]*zm[ \t]*$", re.sub(r"<!--.*?-->", "", text, flags=re.S))[0]
    named = re.compile(r"(?i)^\W*paragraph[-_ ]?id\b|paragraph[-_]id[ \t]*[:=]")
    exact = re.compile(r"(?i)^[ \t]*paragraph-id[ \t]*:[ \t]*([A-Za-z0-9_-]+)[ \t]*$")
    ids = set()
    for source, readable in ((comments, True), (header, False)):
        for row in source.splitlines():
            if not named.search(row.strip()):
                continue
            found = exact.match(row)
            if not (readable and found):
                raise CannotRun("cannot parse the paragraph-id line: %s" % clip(row.strip()))
            ids.add(found.group(1))
    if len(ids) > 1:
        raise CannotRun("the draft names more than one paragraph-id")
    return ids.pop() if ids else ""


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
    blocks, hrefs = [], []
    parse_lines(lines, [], blocks, hrefs)
    return blocks, hrefs


def saved_blocks(doc):
    blocks, hrefs = [], []
    # Anything the comparison cannot express: an image, button, video, code block,
    # line break, italic. Each one is UNKNOWN, so the run cannot pass.
    unsupported = []

    def block_text(node):
        triples = []

        def walk(item):
            if not isinstance(item, dict):
                return
            kind = item.get("type")
            if kind != "text":
                unsupported.append("a %s node" % kind)
                triples.append((" ", None, False))
            else:
                target, bold = None, False
                for mark in item.get("marks") or []:
                    name = mark.get("type") if isinstance(mark, dict) else mark
                    href = (mark.get("attrs") or {}).get("href") if name == "link" else None
                    if href:
                        target = href
                        hrefs.append(href)
                    elif name == "bold":
                        bold = True
                    else:
                        unsupported.append("a %s mark on %r" % (name, clip(item.get("text"))))
                triples.extend((char, target, bold) for char in item.get("text") or "")
            for child in item.get("content") or []:
                walk(child)

        for child in node.get("content") or []:
            walk(child)
        return flatten(triples)

    def add(containers, leaf, node):
        text, links, bolds = block_text(node)
        if text:
            blocks.append((" > ".join(containers + [leaf]), text, links, bolds))

    def take(node, containers, item=None):
        kind = node.get("type")
        if kind == "heading":
            level = (node.get("attrs") or {}).get("level") or 2
            add(containers + ([item] if item else []), "heading %d" % int(level), node)
        elif kind == "paragraph":
            add(containers, item or "paragraph", node)
        elif kind == "horizontalRule":
            blocks.append((" > ".join(containers + ["divider"]), "", (), ()))
        elif kind in EMBEDS:
            unsupported.append("a %s node" % kind)
            blocks.append((" > ".join(containers + [item or "paragraph"]), EMBED, None, ()))
        elif kind in ("bulletList", "orderedList"):
            start = (node.get("attrs") or {}).get("start") or 1
            outer = containers + ([item] if item else [])
            for n, entry in enumerate(node.get("content") or []):
                if not isinstance(entry, dict):
                    continue
                mark = "bullet item" if kind == "bulletList" else "numbered item %d" % (int(start) + n)
                if entry.get("type") != "listItem":
                    unsupported.append("a %s node" % entry.get("type"))
                for at, child in enumerate(entry.get("content") or []):
                    if isinstance(child, dict):
                        take(child, outer, mark if at == 0 else mark + " (continued)")
        elif kind == "blockquote":
            outer = containers + ([item] if item else [])
            for child in node.get("content") or []:
                if isinstance(child, dict):
                    take(child, outer + ["quote"])
        else:
            unsupported.append("a %s node" % kind)
            for child in node.get("content") or []:
                if isinstance(child, dict) and child.get("type") != "text":
                    take(child, containers, item)

    for node in doc.get("content") or []:
        if isinstance(node, dict):
            take(node, [])
    return blocks, hrefs, unsupported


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
        blocks, hrefs = blocks_from_markdown(markdown, require_zm=False)
        return blocks, hrefs, [], "markdown"
    raise CannotRun("the read-back has no json and no markdown")


def anchors(text, spans):
    return ", ".join("[%s](%s)" % (text[start:end], href) for start, end, href in spans) or "(none)"


def bolded(text, spans):
    return ", ".join(repr(text[start:end]) for start, end, _ in spans) or "(none)"


def shown(block):
    return "(none)" if block is None else "%s %r" % (block[0], clip(block[1]))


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
    want, want_hrefs = blocks_from_markdown(draft_text, require_zm=True)
    if not want:
        raise CannotRun("the draft body is empty")
    got, got_hrefs, unsupported, source = saved_body(post)
    want_id = extract_paragraph_id(draft_text)
    want, got, embedded = pair_embeds(want, got)
    for href in embedded:
        want_hrefs.remove(href)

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

    signed = [block for block in got if re.match(r"(?:- )?BetterCallZaal\b", block[1])]
    if signed:
        as_list = "item" in signed[-1][0]
        line(not as_list, "signature is a plain paragraph" if not as_list
             else "signature was saved as a bullet list item, not a paragraph")
    for found in sorted(set(unsupported)):
        unknown.append("cannot compare %s in the saved document" % found)
        print("UNKNOWN  " + unknown[-1])
    if [block[:2] for block in want] == [block[:2] for block in got]:
        line(True, "body: %d paragraph(s) match the %s" % (len(want), source))
        for i, (left, right) in enumerate(zip(want, got)):
            added = [s for s in right[2] if s not in left[2] and own_text(right[1][s[0]:s[1]], s[2])]
            if left[2] != tuple(s for s in right[2] if s not in added):
                line(False, "body paragraph %d links: draft %s saved %s"
                     % (i + 1, anchors(left[1], left[2]), anchors(right[1], right[2])))
            if left[3] != right[3]:
                line(False, "body paragraph %d bold: draft %s saved %s"
                     % (i + 1, bolded(left[1], left[3]), bolded(right[1], right[3])))
    else:
        line(False, "body: draft has %d paragraph(s), saved %s has %d" % (len(want), source, len(got)))
        for i in range(max(len(want), len(got))):
            left = want[i] if i < len(want) else None
            right = got[i] if i < len(got) else None
            if left is None or right is None or left[:2] != right[:2]:
                line(False, "body paragraph %d: draft %s saved %s" % (i + 1, shown(left), shown(right)))
                break
    missing = [href for href in want_hrefs if href not in got_hrefs]
    if not want_hrefs:
        line(True, "links: the draft body has no markdown links")
    else:
        detail = "" if not missing else ": missing " + ", ".join(missing)
        line(not missing, "links: %d href(s) from the draft are in the saved document%s" % (len(want_hrefs), detail))
    # The other direction: a link in the saved document that the approved file does not
    # carry, such as one left over from an earlier save or added in the app.
    spans = [(block[1][start:end], href) for block in got for start, end, href in block[2]]
    selves = {href for shown, href in spans if own_text(shown, href)}
    selves -= {href for shown, href in spans if not own_text(shown, href)}
    extra = sorted(set(href for href in got_hrefs if href not in want_hrefs and href not in selves))
    line(not extra, "links: no saved href is missing from the draft" if not extra
         else "links: saved document has href(s) the draft does not: " + ", ".join(extra))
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
