#!/usr/bin/env python3
"""test-edition-snapshot.py - the SQL is counts only, and it is not executed."""
import os, subprocess, sys

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "edition-snapshot.py")
PID = "gzTAyN6mQ2tLvSPRHgcm"
FAILS = []
FORBIDDEN = ("subscribing_user_id", "is_opened_code", "email", "wallet", "session_fingerprint", ";")


def run(*args):
    return subprocess.run([sys.executable, SCRIPT, *args], capture_output=True, text=True)


def expect(label, result, code, text=None, absent=()):
    blob = result.stdout + result.stderr
    ok = result.returncode == code and (text is None or text in blob)
    ok = ok and all(item not in blob for item in absent)
    print("%s  %s: exit %d" % ("PASS" if ok else "FAIL", label, result.returncode))
    if not ok:
        FAILS.append(label)
        print(blob)


good = run(PID)
expect("prints both windows and names the tool", good, 0, "opens_24h")
expect("the lifetime row is in the same print", good, 0, "newsletter_unique_opens")
expect("search and AI is a separate read", good, 0, "analytics-search-ai")
PEOPLE = "COUNT(DISTINCT COALESCE(m.subscribing_user_id, m.id::text))"
counted = good.stdout.count(PEOPLE)
print("%s  all five age columns count people: %d" % ("PASS" if counted == 5 else "FAIL", counted))
if counted != 5 or "COUNT(*)" in good.stdout:
    FAILS.append("age columns count people")
good.stdout = good.stdout.replace(PEOPLE, "")
expect("no subscriber column outside the counts, and no semicolon", good, 0, absent=FORBIDDEN)
expect("the id is bound as firestore_id", good, 0, "firestore_id = '%s'" % PID)
expect("a quote in the id is refused", run("abc'; DROP"), 2, "CANNOT RUN")
expect("a short id is refused", run("abc"), 2, "CANNOT RUN")
expect("usage", run(), 2, "usage")

print("\n%d failed: %s" % (len(FAILS), FAILS) if FAILS else "\nall passed")
sys.exit(1 if FAILS else 0)
