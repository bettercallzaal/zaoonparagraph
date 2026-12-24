#!/usr/bin/env python3
"""test-edition-snapshot.py - the SQL is counts only, and it is not executed."""
import os, re, sqlite3, subprocess, sys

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
# Run the age SELECT on SQLite, with the three Postgres-only spellings swapped out.
def ages(rows, pid=PID):
    sql = next(l for l in run(PID).stdout.splitlines() if l.startswith("SELECT NULLIF"))
    sql = sql.replace("m.id::text", "CAST(m.id AS TEXT)")
    sql = re.sub(r"m\.sent_at \+ INTERVAL '(\d+) hours'", r"datetime(m.sent_at, '+\1 hours')", sql)
    sql = re.sub(r"MAX\(m\.sent_at\) \+ INTERVAL '(\d+) hours'", r"datetime(MAX(m.sent_at), '+\1 hours')", sql)
    sql = sql.replace("NOW()", "datetime('now')")
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE posts (id, firestore_id)")
    db.execute("CREATE TABLE newsletter_metrics (id, post_id, subscribing_user_id, sent_at, first_opened_at)")
    db.execute("CREATE TABLE newsletter_link_clicks (newsletter_metric_id, created_at)")
    db.execute("INSERT INTO posts VALUES (1, ?)", (pid,))
    for n, hours_ago in enumerate(rows):
        db.execute("INSERT INTO newsletter_metrics VALUES (?, 1, ?, datetime('now', ?), NULL)",
                   (n, "u%d" % n, "-%d hours" % hours_ago))
    return db.execute(sql).fetchone()


for label, got, want in (
    ("a post id that is not found is unknown, not 0", ages([100], "otherpost99"), (None,) * 5),
    ("a post with no sends is unknown", ages([]), (None,) * 5),
    ("1 hour after sending, neither window is filled", ages([1]), (1, None, None, None, None)),
    ("30 hours after, only the 24h window is filled", ages([30]), (1, 0, None, 0, None)),
    ("100 hours after, both windows are real zeros", ages([100]), (1, 0, 0, 0, 0)),
):
    print("%s  %s: %s" % ("PASS" if got == want else "FAIL", label, got))
    if got != want:
        FAILS.append(label)

expect("the id is bound as firestore_id", good, 0, "firestore_id = '%s'" % PID)
expect("a quote in the id is refused", run("abc'; DROP"), 2, "CANNOT RUN")
expect("a short id is refused", run("abc"), 2, "CANNOT RUN")
expect("usage", run(), 2, "usage")

print("\n%d failed: %s" % (len(FAILS), FAILS) if FAILS else "\nall passed")
sys.exit(1 if FAILS else 0)
