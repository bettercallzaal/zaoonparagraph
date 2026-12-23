#!/usr/bin/env python3
"""Print the read-only analytics-query SQL for one edition. It does not run it.

    python3 automation/edition-snapshot.py <post-id>

The post id is the Paragraph id (posts.firestore_id), the same id get-post
returns. Pass each SELECT to the MCP tool analytics-query, or to
automation/analytics.sh --sql. Do not add a semicolon, and do not add
is_opened_code, email, wallet, or any other subscriber column.
subscribing_user_id appears only inside COUNT(DISTINCT ...), so that
recipients, opens and clickers count people rather than metric rows. The
result of these two statements is counts only.

Columns were read from analytics-schema on 2026-12-16:
  opens at 24h and 72h use newsletter_metrics.first_opened_at against sent_at
  there is no first_clicked_at. clickers at those ages use
  newsletter_link_clicks.created_at, the row's first recorded click
  post_analytics_summary is the lifetime row, not an age window
  search and AI visits are not in this schema. Those are analytics-search-ai

Exit 0 and the SQL on stdout. Exit 2 if the id is not a Paragraph post id.
"""
import re, sys

ID_RE = re.compile(r"^[A-Za-z0-9]{8,64}$")
FORBIDDEN = (
    "subscribing_user_id",
    "is_opened_code",
    "email",
    "wallet",
    "session_fingerprint",
)


# One person can have more than one metric row for a post, so people are counted,
# not rows. The id is only ever counted, never selected. A row with no user id
# still counts once.
PERSON = "COALESCE(m.subscribing_user_id, m.id::text)"
COUNT_PEOPLE = "COUNT(DISTINCT " + PERSON + ")"


def after(hours, count):
    """The count, or NULL (unknown) until the window is over for every send.

    With no rows, or nothing sent, MAX(m.sent_at) is NULL and so is the result,
    so a wrong post id or an unsent post does not read as 0.
    """
    return (
        "CASE WHEN MAX(m.sent_at) + INTERVAL '%d hours' <= NOW() THEN %s END" % (hours, count)
    )


def queries(post_id):
    if not ID_RE.fullmatch(post_id or ""):
        raise ValueError("post id must be 8 to 64 letters and digits, the Paragraph id")
    quoted = "'" + post_id + "'"
    lifetime = (
        "SELECT s.title, s.slug, s.newsletter_sent, s.newsletter_unique_opens, "
        "s.newsletter_unique_clicks, s.newsletter_unsubscribes, s.open_rate, s.ctr, "
        "s.total_views, s.unique_viewers "
        "FROM post_analytics_summary s "
        "JOIN posts p ON p.id = s.post_id "
        "WHERE p.firestore_id = %s" % quoted
    )
    opened = (
        COUNT_PEOPLE + " FILTER (WHERE m.first_opened_at IS NOT NULL "
        "AND m.first_opened_at <= m.sent_at + INTERVAL '%d hours')"
    )
    clicked = (
        COUNT_PEOPLE + " FILTER (WHERE EXISTS ("
        "SELECT 1 FROM newsletter_link_clicks c "
        "WHERE c.newsletter_metric_id = m.id "
        "AND c.created_at <= m.sent_at + INTERVAL '%d hours'))"
    )
    ages = (
        "SELECT "
        "NULLIF(" + COUNT_PEOPLE + " FILTER (WHERE m.sent_at IS NOT NULL), 0) AS recipients, "
        + after(24, opened % 24) + " AS opens_24h, "
        + after(72, opened % 72) + " AS opens_72h, "
        + after(24, clicked % 24) + " AS clickers_24h, "
        + after(72, clicked % 72) + " AS clickers_72h "
        "FROM newsletter_metrics m "
        "JOIN posts p ON p.id = m.post_id "
        "WHERE p.firestore_id = %s" % quoted
    )
    for name in FORBIDDEN:
        if name in lifetime or name in ages.replace(COUNT_PEOPLE, ""):
            raise RuntimeError("snapshot SQL named %s" % name)
    return lifetime, ages


def main(argv):
    if len(argv) != 2 or argv[1] in ("-h", "--help"):
        print("usage: edition-snapshot.py <post-id>", file=sys.stderr)
        return 2
    try:
        lifetime, ages = queries(argv[1])
    except ValueError as exc:
        print("CANNOT RUN: " + str(exc), file=sys.stderr)
        return 2
    print("Read-only snapshot for %s. These statements are not executed here." % argv[1])
    print("Pass each one to analytics-query. Do not add subscriber columns, and do not add a semicolon.")
    print()
    print("-- lifetime, from post_analytics_summary. Not an age window.")
    print(lifetime)
    print()
    print("-- recipients, opens and clickers at 24h and 72h. Each counts people, not rows.")
    print("-- Opens use first_opened_at. Clickers use newsletter_link_clicks.created_at,")
    print("-- because the schema has no first_clicked_at. Confirmed from analytics-schema on 2026-12-16.")
    print("-- An empty (NULL) value is unknown, not 0: no send was found, or the 24 or 72")
    print("-- hours are not over yet.")
    print(ages)
    print()
    print("Search and AI visits are not in analytics-query. Call analytics-search-ai")
    print("(period weekly, or all) and read topContent for this edition's slug.")
    print("Crawler rows are empty when crawlerTrackingAvailable is false.")
    print("get-me is the plan and the credits left. Do not copy a subscriber list into the repo.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
