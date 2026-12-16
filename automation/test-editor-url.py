#!/usr/bin/env python3
"""test-editor-url.py - the real script, and the desk link that must match it."""
import os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SCRIPT = os.path.join(HERE, "editor-url.py")
APP = "https://app.paragraph.com/editor/"
PID = "gzTAyN6mQ2tLvSPRHgcm"
FAILS = []


def run(*args):
    return subprocess.run([sys.executable, SCRIPT, *args], capture_output=True, text=True)


def expect(label, result, code, text):
    blob = result.stdout + result.stderr
    ok = result.returncode == code and text in blob
    print("%s  %s: exit %d" % ("PASS" if ok else "FAIL", label, result.returncode))
    if not ok:
        FAILS.append(label)
        print(blob)


expect("a bare id", run(PID), 0, APP + PID)
expect("the MCP host", run("https://paragraph.com/editor/" + PID), 0, APP + PID)
expect("http and a trailing slash", run("http://www.paragraph.com/editor/" + PID + "/"), 0, APP + PID)
expect("already the app host, query dropped", run("https://app.paragraph.com/editor/" + PID + "?x=1"), 0, APP + PID)
expect("no scheme", run("paragraph.com/editor/" + PID), 0, APP + PID)
expect("a reader URL is refused", run("https://blog.thezao.com/year-of-the-zabal-day-349"), 2, "REFUSED")
expect("a publication URL is refused", run("https://paragraph.com/@thezao/year-of-the-zabal-day-349"), 2, "REFUSED")
expect("a short id is refused", run("abc"), 2, "REFUSED")
expect("an empty argument is refused", run(""), 2, "REFUSED")
expect("usage", run(), 2, "usage")

both = run("https://paragraph.com/editor/" + PID, PID)
if both.returncode == 0 and both.stdout.strip().splitlines() == [APP + PID, APP + PID]:
    print("PASS  two arguments, two app links")
else:
    FAILS.append("two arguments")
    print("FAIL  two arguments\n" + both.stdout + both.stderr)

app = open(os.path.join(ROOT, "dashboard/public/app.js"), encoding="utf-8").read()
desk_ok = "https://app.paragraph.com/editor/" in app and "https://paragraph.com/editor/" not in app
print("%s  the desk Open editor link uses app.paragraph.com" % ("PASS" if desk_ok else "FAIL"))
if not desk_ok:
    FAILS.append("desk link")

print("\n%d failed: %s" % (len(FAILS), FAILS) if FAILS else "\nall passed")
sys.exit(1 if FAILS else 0)
