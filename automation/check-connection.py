#!/usr/bin/env python3
"""Say whether the Paragraph MCP connection is signed in, before a draft is due.

Why: the hosted Paragraph MCP (https://mcp.paragraph.com/mcp) is a browser
sign-in that Claude Code holds per machine. It lapses, nothing says so, and the
first sign is a draft that cannot be made (ORD-2321, a repeat). How long a
sign-in lasts is still not measured.

What it does: reads the listing `claude mcp list` prints, finds the line for
the server named `paragraph`, and reports one of three answers.

    python3 automation/check-connection.py                  # runs `claude mcp list`
    python3 automation/check-connection.py --input FILE     # reads a saved listing
    python3 automation/check-connection.py --input -        # reads the listing on stdin

    CONNECTED   exit 0   the line says Connected
    WARN        exit 1   the line says anything else, first time seen
    LAPSED      exit 1   the same, and the warning was already given
    NOT KNOWN   exit 2   the state could not be read

What it never does: sign in, open a browser, call a Paragraph tool, read a
token or credentials file, or try another way in. When it cannot read the
state it says NOT KNOWN. It does not say fine.

Warn once: the first WARN writes a marker so the lane posts the warning one
time, not on every start. CONNECTED removes the marker, so the next lapse
warns again. NOT KNOWN leaves it alone.
Marker file: PARAGRAPH_CONNECTION_STATE, default
automation/.connection-warned.json (gitignored, per machine).

The listing command is `claude`, or CLAUDE_BIN when that is set.
"""
import json, os, re, shutil, subprocess, sys, time
from urllib.parse import urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
STATE = os.environ.get("PARAGRAPH_CONNECTION_STATE") or os.path.join(HERE, ".connection-warned.json")
SERVER = "paragraph"
HOST = "mcp.paragraph.com"
TIMEOUT = 120
ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")

CONNECTED, LAPSED, UNKNOWN = "connected", "lapsed", "unknown"


def parse(listing):
    """Return (state, detail) from the text of `claude mcp list`."""
    found = []
    for raw in ANSI.sub("", listing or "").splitlines():
        line = raw.strip()
        # A server line is "<name>: <url or command> - <status>".
        if ": " not in line or " - " not in line:
            continue
        name, rest = line.split(": ", 1)
        target, status = rest.rsplit(" - ", 1)
        # The status starts with a mark (a tick, a cross, a bang). Drop it.
        status = re.sub(r"^[^A-Za-z]+", "", status).strip()
        url = target.split()[0] if target.split() else ""
        host = (urlparse(url).hostname or "").lower()
        found.append((name.strip(), host, status))

    rows = [r for r in found if r[0].lower() == SERVER]
    if not rows:
        # Fall back to the address only when no server carries the name.
        rows = [r for r in found if r[1] == HOST]
    if not rows:
        return UNKNOWN, "no line for the %s server in the listing" % SERVER
    statuses = sorted({r[2] for r in rows})
    if len(statuses) > 1:
        return UNKNOWN, "more than one %s line, and they disagree: %s" % (SERVER, "; ".join(statuses))
    status = statuses[0]
    if not status:
        return UNKNOWN, "the %s line has no status text" % SERVER
    if status == "Connected":
        return CONNECTED, status
    return LAPSED, status


def read_listing(source):
    """Return (text, problem). Exactly one of them is None."""
    if source == "-":
        return sys.stdin.read(), None
    if source:
        try:
            with open(source, encoding="utf-8", errors="replace") as f:
                return f.read(), None
        except OSError as err:
            return None, "could not read %s (%s)" % (source, err.__class__.__name__)
    name = os.environ.get("CLAUDE_BIN") or "claude"
    binary = shutil.which(name)
    if not binary:
        return None, "the %s command was not found on this machine" % name
    try:
        done = subprocess.run([binary, "mcp", "list"], capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=TIMEOUT,
                              stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired:
        return None, "`claude mcp list` did not answer in %d seconds" % TIMEOUT
    except OSError as err:
        return None, "`claude mcp list` could not be started (%s)" % err.__class__.__name__
    # A non-zero exit can still carry a full listing (a session hook failing
    # after the list prints). The text decides, and no text means not known.
    return done.stdout or "", None


def warned_at():
    try:
        with open(STATE, encoding="utf-8") as f:
            return json.load(f).get("warned_at")
    except (OSError, ValueError, AttributeError):
        return None


def main(argv):
    source, machine = None, "this machine"
    args = argv[1:]
    while args:
        flag = args.pop(0)
        if flag in ("-h", "--help"):
            print(__doc__.strip())
            return 0
        if flag in ("--input", "--machine") and args:
            value = args.pop(0)
            if flag == "--input":
                source = value
            else:
                machine = value
            continue
        print("usage: check-connection.py [--input FILE|-] [--machine NAME]", file=sys.stderr)
        print("NOT KNOWN: the check was called wrongly, so the Paragraph connection was not read.")
        return 2

    listing, problem = read_listing(source)
    if problem:
        state, detail = UNKNOWN, problem
    else:
        state, detail = parse(listing)

    if state == CONNECTED:
        if os.path.isfile(STATE):
            try:
                os.remove(STATE)
            except OSError:
                pass
        print("CONNECTED: the paragraph connection on %s shows Connected." % machine)
        return 0

    if state == UNKNOWN:
        print("NOT KNOWN: the Paragraph connection state on %s could not be read: %s." % (machine, detail))
        print("This is not a pass. Do not sign in and do not try another way in. Report it as not known.")
        return 2

    earlier = warned_at()
    if earlier:
        print("LAPSED: the paragraph connection on %s shows \"%s\", not Connected." % (machine, detail))
        print("Already warned at %s. Do not post the warning again." % earlier)
        return 1
    stamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    print("WARN: the paragraph connection on %s shows \"%s\", not Connected." % (machine, detail))
    print("No draft can be made from %s until Zaal signs in again." % machine)
    print("Zaal, one time: in Claude Code on %s type /mcp, pick paragraph, and sign in." % machine)
    print("Post this warning once. Do not sign in for him and do not try another way in.")
    try:
        with open(STATE, "w", encoding="utf-8") as f:
            json.dump({"warned_at": stamp, "status": detail}, f)
    except OSError as err:
        print("The warn-once marker could not be written (%s), so the next start will warn again." % err.__class__.__name__)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
