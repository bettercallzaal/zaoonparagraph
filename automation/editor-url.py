#!/usr/bin/env python3
"""Turn an MCP editorUrl, or a bare post id, into the app editor link.

create-post and update-post on the hosted MCP build editorUrl as
https://paragraph.com/editor/<id>. That is package @paragraph-com/mcp 4.2.0:
PARAGRAPH_FRONTEND is https://paragraph.com, and buildPostUrls appends
/editor/<id>. get-post does not return editorUrl at all, only the id.
Checked 2026-12-16 without signing in: https://paragraph.com/editor/<id>
answers 307 to https://paragraph.com/login, and
https://app.paragraph.com/editor/<id> answers 200.

    python3 automation/editor-url.py <editorUrl-or-id> [<more>...]

Prints one https://app.paragraph.com/editor/<id> per argument.
Exit 0 when every argument normalized. Exit 2 when one is a reader URL,
an empty value, or anything that is not an editor link.
"""
import re, sys
from urllib.parse import unquote, urlparse

APP = "https://app.paragraph.com/editor/"
HOSTS = {"paragraph.com", "www.paragraph.com", "app.paragraph.com"}
# Paragraph post ids are the firestore ids, such as gzTAyN6mQ2tLvSPRHgcm.
ID_RE_TEXT = r"[A-Za-z0-9]{8,64}"


def normalize(raw):
    text = (raw or "").strip()
    if not text:
        raise ValueError("empty")
    if "://" not in text and "/" not in text:
        if not _id_ok(text):
            raise ValueError("not a post id")
        return APP + text
    if "://" not in text:
        text = "https://" + text
    parsed = urlparse(text)
    if parsed.scheme not in ("http", "https"):
        raise ValueError("not an http link")
    host = (parsed.hostname or "").lower()
    if host not in HOSTS:
        raise ValueError("host %s is not the Paragraph editor" % (host or "(none)"))
    parts = [unquote(p) for p in parsed.path.split("/") if p]
    if len(parts) != 2 or parts[0] != "editor" or not _id_ok(parts[1]):
        raise ValueError("path is not /editor/<id>")
    return APP + parts[1]


def _id_ok(value):
    return re.fullmatch(ID_RE_TEXT, value or "") is not None


def main(argv):
    if len(argv) < 2 or argv[1] in ("-h", "--help"):
        print("usage: editor-url.py <editorUrl-or-id> [<more>...]", file=sys.stderr)
        return 2
    failed = False
    for raw in argv[1:]:
        try:
            print(normalize(raw))
        except ValueError as exc:
            print("REFUSED: %s: %s" % (raw, exc), file=sys.stderr)
            failed = True
    return 2 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
