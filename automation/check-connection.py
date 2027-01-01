#!/usr/bin/env python3
"""Say whether the Paragraph MCP connection is signed in, before a draft is due.

Why: the hosted Paragraph MCP (https://mcp.paragraph.com/mcp) is a browser
sign-in that Claude Code holds per machine. It lapses, nothing says so, and the
first sign is a draft that cannot be made (ORD-2321, a repeat). How long a
sign-in lasts is still not measured.

What it does: reads the listing `claude mcp list` prints, finds the line for
the server named `paragraph`, and reports one of four answers.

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
time, not on every start. The marker is written only after the warning was
really printed. It runs out after 24 hours, so a lapse that is still there, or
a new one, warns again. A marker dated in the future or one that cannot be read
warns too. CONNECTED removes the marker. NOT KNOWN leaves it alone.
Marker file: PARAGRAPH_CONNECTION_STATE, default
automation/.connection-warned.json (gitignored, per machine).

The listing command is `claude`, or CLAUDE_BIN when that is set.
"""
import calendar, json, os, re, shutil, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
STATE = os.environ.get("PARAGRAPH_CONNECTION_STATE") or os.path.join(HERE, ".connection-warned.json")
# The lane's tools are mcp__paragraph__*, so only a server with exactly this
# name counts. Another name at the Paragraph address (for example
# "claude.ai Paragraph", whose tools are mcp__claude_ai_Paragraph__*) does not.
SERVER = "paragraph"
TIMEOUT = 120
MARKER_HOURS = 24
STAMP = "%Y-%m-%dT%H:%M:%SZ"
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
        # The status is everything after the first " - ", so the whole of it
        # has to be Connected. "Failed - Connected" is not.
        status = rest.split(" - ", 1)[1]
        # The status starts with a mark (a tick, a cross, a bang). Drop it.
        status = re.sub(r"^[^A-Za-z]+", "", status).strip()
        found.append((name.strip(), status))

    rows = [r for r in found if r[0] == SERVER]
    if not rows:
        return UNKNOWN, "no line for a server named %s in the listing" % SERVER
    statuses = sorted({r[1] for r in rows})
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
    if source is not None:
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
    """Return the marker's time text when it still holds, else None.

    It holds only when it can be read, is not dated in the future, and is not
    older than MARKER_HOURS. Anything else means warn again.
    """
    try:
        with open(STATE, encoding="utf-8") as f:
            text = json.load(f).get("warned_at")
        age = time.time() - calendar.timegm(time.strptime(text, STAMP))
    except (OSError, ValueError, AttributeError, TypeError, OverflowError):
        return None
    if age < 0 or age > MARKER_HOURS * 3600:
        return None
    return text


def say_warning(lines):
    """Print the warning and flush it. True only when it really went out."""
    if sys.stdout is None:
        return False
    try:
        for line in lines:
            print(line)
        sys.stdout.flush()
        return True
    except (OSError, ValueError):
        # Nobody can read the output. Point it at nothing so the exit is quiet.
        try:
            os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        except (OSError, ValueError):
            pass
        return False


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
            if flag == "--machine":
                machine = value
                continue
            if value:
                source = value
                continue
            # An empty --input must never fall through to the live command.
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
        print("It warns again %d hours after that, or after a run that sees it connected." % MARKER_HOURS)
        return 1
    stamp = time.strftime(STAMP, time.gmtime())
    shown = say_warning([
        "WARN: the paragraph connection on %s shows \"%s\", not Connected." % (machine, detail),
        "No draft can be made from %s until Zaal signs in again." % machine,
        "Zaal, one time: in Claude Code on %s type /mcp, pick paragraph, and sign in." % machine,
        "Post this warning once. Do not sign in for him and do not try another way in.",
    ])
    if not shown:
        # The warning did not go out, so no marker: the next start warns.
        print("check-connection.py: the warning could not be printed, so no marker was written.", file=sys.stderr)
        return 1
    try:
        with open(STATE, "w", encoding="utf-8") as f:
            json.dump({"warned_at": stamp, "status": detail}, f)
    except OSError as err:
        print("The warn-once marker could not be written (%s), so the next start will warn again." % err.__class__.__name__)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
