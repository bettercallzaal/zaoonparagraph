#!/usr/bin/env python3
"""test-check-readback.py - the real script against fixture files. No network."""
import json, os, subprocess, sys, tempfile

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "check-readback.py")
FAILS = []
DRAFT = """# Year of the ZABAL - Day 9

<!--
subtitle: One tap to listen.
-->

zm

New here? The ZAO is a community of creators and builders. Every day I write down what we built, so anyone can follow along.

One tap on a cover now starts the song. See [Sparkz](https://trysparkz.com).

- BetterCallZaal on behalf of the ZABAL Team
"""
FIELD = """# Year of the ZABAL - Day 9

<!-- SUBTITLE (Paragraph field): One tap to listen. -->

zm

New here? The ZAO is a community of creators and builders. Every day I write down what we built, so anyone can follow along.

One tap on a cover now starts the song. See [Sparkz](https://trysparkz.com).

- BetterCallZaal on behalf of the ZABAL Team
"""


def paragraph(*nodes):
    return {"type": "paragraph", "content": list(nodes)}


def text(value, href=None):
    node = {"type": "text", "text": value}
    if href:
        node["marks"] = [{"type": "link", "attrs": {"href": href}}]
    return node


def document():
    return {"type": "doc", "content": [
        paragraph(text("zm")),
        paragraph(text("New here? The ZAO is a community of creators and builders. Every day I write down what we built, so anyone can follow along.")),
        paragraph(
            text("One tap on a cover now starts the song. See "),
            text("Sparkz", "https://trysparkz.com"),
            text("."),
        ),
        paragraph(text("- BetterCallZaal on behalf of the ZABAL Team")),
    ]}


def post(**over):
    base = {
        "id": "madeupid00",
        "title": "Year of the ZABAL - Day 9",
        "subtitle": "One tap to listen.",
        "status": "draft",
        "json": document(),
    }
    base.update(over)
    return base


def run(draft, payload, *flags):
    with tempfile.TemporaryDirectory() as folder:
        draft_path = os.path.join(folder, "draft.md")
        post_path = os.path.join(folder, "post.json")
        open(draft_path, "w", encoding="utf-8").write(draft)
        json.dump(payload, open(post_path, "w", encoding="utf-8"))
        return subprocess.run([sys.executable, SCRIPT, draft_path, post_path, *flags], capture_output=True, text=True)


def expect(label, result, code, text):
    blob = result.stdout + result.stderr
    ok = result.returncode == code and text in blob
    print("%s  %s: exit %d" % ("PASS" if ok else "FAIL", label, result.returncode))
    if not ok:
        FAILS.append(label)
        print(blob)


expect("a matching Tiptap document passes", run(DRAFT, post()), 0, "All checks passed")
expect("json as a string, the shape get-post returns, passes", run(DRAFT, post(json=json.dumps(document()))), 0, "match the json")
expect("a wrapped post object passes", run(DRAFT, {"post": post()}), 0, "All checks passed")
expect("the SUBTITLE field comment passes", run(FIELD, post()), 0, "subtitle matches")

stale = document()
stale["content"][2] = paragraph(text("Yesterday's notes are still in the draft."))
expect("old body text fails", run(DRAFT, post(json=stale)), 1, "Yesterday's notes are still in the draft.")
expect("a published status fails", run(DRAFT, post(status="published")), 1, "expected draft")
expect("a changed subtitle fails", run(DRAFT, post(subtitle="Some other line.")), 1, "Some other line.")
expect("sendNewsletter true fails", run(DRAFT, post(sendNewsletter=True)), 1, "sendNewsletter is true")
expect("a schedule fails", run(DRAFT, post(scheduledAt=1797395689023)), 1, "scheduledAt is set")

nolink = document()
nolink["content"][2] = paragraph(text("One tap on a cover now starts the song. See Sparkz."))
expect("a dropped link fails", run(DRAFT, post(json=nolink)), 1, "missing https://trysparkz.com")

extra = document()
extra["content"].append(paragraph(text("And a paragraph from the previous save.")))
expect("an extra saved paragraph fails", run(DRAFT, post(json=extra)), 1, "saved json has 5")

added = document()
added["content"][2] = paragraph(
    text("One tap on a cover now starts the song. See "),
    text("Sparkz", "https://trysparkz.com"),
    text(" and "),
    text("this", "https://example.com/old-save"),
    text("."),
)
added_draft = DRAFT.replace("[Sparkz](https://trysparkz.com).", "[Sparkz](https://trysparkz.com) and this.")
expect("an extra saved link fails", run(added_draft, post(json=added)), 1, "the draft does not: https://example.com/old-save")

IDDRAFT = DRAFT.replace("subtitle: One tap to listen.", "subtitle: One tap to listen.\nparagraph-id: madeupid00")
expect("a matching paragraph-id passes", run(IDDRAFT, post()), 0, "post id matches")
expect("a wrong edition id fails", run(IDDRAFT, post(id="otherpost99")), 1, "wrong edition")

escaped = DRAFT.replace("- BetterCallZaal", "\\- BetterCallZaal").replace("starts the song.", "starts   the\nsong.")
expect("escaped bullet and wrapped whitespace still pass", run(escaped, post()), 0, "All checks passed")

shaped = DRAFT.replace("One tap on a cover", "## What changed\n\n- One tap on a cover")
shaped_doc = document()
shaped_doc["content"][2:3] = [
    {"type": "heading", "attrs": {"level": 2}, "content": [text("What changed")]},
    {"type": "bulletList", "content": [{"type": "listItem", "content": [paragraph(
        text("One tap on a cover now starts the song. See "),
        text("Sparkz", "https://trysparkz.com"),
        text("."),
    )]}]},
]
expect("a heading and a bullet list in both pass", run(shaped, post(json=shaped_doc)), 0, "All checks passed")
flat = document()
flat["content"][2:3] = [paragraph(text("What changed")), document()["content"][2]]
expect("a heading saved as a plain paragraph fails", run(shaped, post(json=flat)), 1, "body paragraph")
bulleted = document()
bulleted["content"][3] = {"type": "bulletList", "content": [{"type": "listItem", "content": [
    paragraph(text("BetterCallZaal on behalf of the ZABAL Team"))]}]}
expect("a signature saved as a bullet fails", run(DRAFT, post(json=bulleted)), 1, "signature was saved as a bullet")

quoted = DRAFT.replace("One tap on a cover", "> One tap on a cover")
quote_doc = document()
quote_doc["content"][2] = {"type": "blockquote", "content": [document()["content"][2]]}
expect("a quote in both passes", run(quoted, post(json=quote_doc)), 0, "All checks passed")
expect("plain text saved as a quote fails", run(DRAFT, post(json=quote_doc)), 1, "body paragraph")
expect("a quote saved as plain text fails", run(quoted, post()), 1, "body paragraph")
literal = document()
literal["content"][2]["content"][0] = text("> One tap on a cover now starts the song. See ")
expect("a quote saved as literal > text fails", run(quoted, post(json=literal)), 1, "body paragraph")
two = DRAFT.replace("One tap on a cover", "> First line\n> wrapped.\n>\n> One tap on a cover")
two_doc = document()
two_doc["content"][2:3] = [{"type": "blockquote", "content": [
    paragraph(text("First line wrapped.")), document()["content"][2]]}]
expect("a two-paragraph quote passes", run(two, post(json=two_doc)), 0, "All checks passed")

def linked(*nodes):
    doc = document()
    doc["content"][2] = paragraph(*nodes)
    return doc


TWO = DRAFT.replace("See [Sparkz](https://trysparkz.com).", "See [one](https://a.example) and [two](https://b.example).")
SEE = "One tap on a cover now starts the song. See "
good_two = linked(text(SEE), text("one", "https://a.example"), text(" and "), text("two", "https://b.example"), text("."))
expect("two links in place pass", run(TWO, post(json=good_two)), 0, "All checks passed")
swapped = linked(text(SEE), text("one", "https://b.example"), text(" and "), text("two", "https://a.example"), text("."))
expect("two links with swapped targets fail", run(TWO, post(json=swapped)), 1, "body paragraph 3 links")
SAME = TWO.replace("https://b.example", "https://a.example")
one_gone = linked(text(SEE), text("one", "https://a.example"), text(" and two."))
expect("one of two links to the same address gone fails", run(SAME, post(json=one_gone)), 1, "body paragraph 3 links")

for label, node in (
    ("image", {"type": "image", "attrs": {"src": "https://a.example/x.png"}}),
    ("horizontalRule", {"type": "horizontalRule"}),
    ("button", {"type": "button", "attrs": {"href": "https://a.example"}}),
    ("video", {"type": "youtube", "attrs": {"src": "https://a.example/v"}}),
    ("code block", {"type": "codeBlock", "content": [text("rm")]}),
):
    more = document()
    more["content"].insert(2, node)
    expect("an extra %s fails" % label, run(DRAFT, post(json=more)), 1, "%s node" % node["type"])
inline = document()
inline["content"][2]["content"].append({"type": "image", "attrs": {"src": "https://a.example/x.png"}})
expect("an image inside a paragraph fails", run(DRAFT, post(json=inline)), 1, "image node")
bold = document()
bold["content"][1]["content"][0]["marks"] = [{"type": "bold"}]
expect("added bold fails", run(DRAFT, post(json=bold)), 1, "bold mark")

md = "zm\n\n" + DRAFT.split("zm\n\n", 1)[1]
expect("a markdown-only read-back is not a pass", run(DRAFT, post(json=None, markdown=md)), 2, "NOT VERIFIED")

expect("a draft with no zm cannot run", run("# Title\n\n<!-- subtitle: news -->\n\nhello\n", post()), 2, "no zm opener")
expect("a JSON value that is not a post cannot run", run(DRAFT, "not-json"), 2, "not a JSON object")
expect("usage", subprocess.run([sys.executable, SCRIPT], capture_output=True, text=True), 2, "usage")

print("\n%d failed: %s" % (len(FAILS), FAILS) if FAILS else "\nall passed")
sys.exit(1 if FAILS else 0)
