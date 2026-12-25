#!/usr/bin/env python3
"""test-check-connection.py - the real script, in a child process, on saved listings.

Three cases the check must tell apart: connected, lapsed, cannot tell.
Nothing here runs `claude`, signs in, or touches the network.
Exit 0 all pass, 1 any fail.
"""
import os, subprocess, sys, tempfile

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "check-connection.py")
FAILS = []
TICK, BANG, CROSS = "\u2714", "!", "\u2718"
HEAD = "Checking MCP server health\u2026\n\n"
OTHER = "claude.ai Notion: https://mcp.notion.com/mcp - %s Connected\n" % TICK
LINE = "paragraph: https://mcp.paragraph.com/mcp (HTTP) - %s\n"

CONNECTED = HEAD + OTHER + LINE % (TICK + " Connected")
LAPSED = HEAD + OTHER + LINE % (BANG + " Needs authentication")
FAILED = HEAD + OTHER + LINE % (CROSS + " Failed to connect")
# Another server is Connected and the paragraph line is absent.
MISSING = HEAD + OTHER
# A second server at the same address must not stand in for a disagreeing one.
SPLIT = CONNECTED + "paragraph: https://mcp.paragraph.com/mcp (HTTP) - %s Needs authentication\n" % BANG
COLOUR = HEAD + "paragraph: https://mcp.paragraph.com/mcp (HTTP) - \x1b[32m%s Connected\x1b[0m\n" % TICK
NOT_CONNECTED = HEAD + LINE % "Not connected"


def run(listing=None, state=None, env=None, args=()):
    full = dict(os.environ, PARAGRAPH_CONNECTION_STATE=state)
    full.update(env or {})
    cmd = [sys.executable, SCRIPT] + list(args)
    if listing is not None:
        cmd += ["--input", "-"]
    return subprocess.run(cmd, input=listing, capture_output=True, text=True, encoding="utf-8", env=full)


def expect(label, done, code, *texts, absent=()):
    out = done.stdout + done.stderr
    ok = done.returncode == code and all(t in out for t in texts) and not any(t in out for t in absent)
    print("%s  %s" % ("PASS" if ok else "FAIL", label))
    if not ok:
        FAILS.append(label)
        print("      wanted exit %d with %r, got exit %d:\n%s" % (code, texts, done.returncode, out))


with tempfile.TemporaryDirectory() as tmp:
    state = os.path.join(tmp, "warned.json")
    fine = ("fine", "ok", "CONNECTED")

    # Case 1: connected.
    expect("connected: exit 0 and says CONNECTED", run(CONNECTED, state), 0, "CONNECTED")
    expect("connected: colour codes do not hide it", run(COLOUR, state), 0, "CONNECTED")
    expect("connected: no marker is written", run(CONNECTED, state), 0, "CONNECTED")
    if os.path.exists(state):
        FAILS.append("marker written while connected")
        print("FAIL  marker written while connected")

    # Case 2: lapsed. Warn the first time, and only the first time.
    expect("lapsed: first start warns with the steps", run(LAPSED, state), 1,
           "WARN", "Needs authentication", "/mcp", absent=("CONNECTED",))
    expect("lapsed: second start does not warn again", run(LAPSED, state), 1,
           "LAPSED", "Already warned", absent=("WARN", "CONNECTED"))
    expect("lapsed: connected again clears the marker", run(CONNECTED, state), 0, "CONNECTED")
    expect("lapsed: the next lapse warns again", run(LAPSED, state), 1, "WARN")
    os.remove(state)
    expect("lapsed: a failed connection is quoted, not called fine", run(FAILED, state), 1,
           "WARN", "Failed to connect", absent=("CONNECTED",))
    os.remove(state)
    expect("lapsed: 'Not connected' is not read as Connected", run(NOT_CONNECTED, state), 1,
           "WARN", "Not connected", absent=("CONNECTED",))
    os.remove(state)

    # Case 3: cannot tell. Never a pass, never a warning that it lapsed.
    expect("cannot tell: no paragraph line", run(MISSING, state), 2, "NOT KNOWN", absent=fine + ("WARN",))
    expect("cannot tell: empty listing", run("", state), 2, "NOT KNOWN", absent=fine + ("WARN",))
    expect("cannot tell: two paragraph lines that disagree", run(SPLIT, state), 2, "NOT KNOWN", absent=fine + ("WARN",))
    expect("cannot tell: the claude command is missing",
           run(None, state, env={"CLAUDE_BIN": "no-such-command-for-this-test"}), 2,
           "NOT KNOWN", "not found", absent=fine + ("WARN",))
    expect("cannot tell: the saved listing is missing",
           run(None, state, args=("--input", os.path.join(tmp, "absent.txt"))), 2,
           "NOT KNOWN", absent=fine + ("WARN",))
    expect("cannot tell: bad usage", run(None, state, args=("--nope",)), 2, "NOT KNOWN", absent=fine)
    if os.path.exists(state):
        FAILS.append("marker written when the state was not known")
        print("FAIL  marker written when the state was not known")
    else:
        print("PASS  cannot tell: no marker is written")

    # Not known must leave an earlier warning in place.
    run(LAPSED, state)
    run(MISSING, state)
    expect("cannot tell: an earlier warning is kept", run(LAPSED, state), 1, "Already warned")

if FAILS:
    print("\n%d case(s) failed." % len(FAILS))
    sys.exit(1)
print("\nAll connection check cases pass.")
