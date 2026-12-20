// The edition-number ledger: blog.thezao.com/{n} and /{year}/{day} read it.
//
// Relay 02 (ORD-2472, 20 Dec 2026): numbers are append-only and keyed by the
// post's immutable Paragraph id, never by position in a live list. So:
//   - a number, once given, always means the same post;
//   - a removed post keeps its number, marked removed (410), and the number is
//     never reused or shifted;
//   - a new post gets the next number when the ledger is updated
//     (node automation/number-ledger.js --write), not before.
// The ledger file is api/_numbers.json (underscore: not a route).
//
// Post numbers and daily links are different things. /{n} counts every web
// edition ever published. /{year}/{day} is the year-specific daily link, because
// day numbers repeat each year: /2025/353 is Year of the ZAO Day 353 and
// /2026/353 is the Day 353 of 2026.
const fs = require("fs");
const path = require("path");

const FILE = path.join(__dirname, "_numbers.json");

function load(file) {
  return JSON.parse(fs.readFileSync(file || FILE, "utf8"));
}

function byNumber(ledger, n) {
  return ledger.entries.find((e) => e.n === n) || null;
}

// First live entry for that year and day. A second edition with the same day in
// the same year is still reachable by its number.
function byDay(ledger, year, dayN) {
  return ledger.entries.find((e) => e.year === year && e.day === dayN && !e.removed) ||
    ledger.entries.find((e) => e.year === year && e.day === dayN) || null;
}

// Day number from the slug ("...-day-353", "...-day-353-ohnahji-...").
function dayFromSlug(slug) {
  const m = /(?:^|-)day-([0-9]{1,3})(?:-|$)/.exec(slug || "");
  return m ? Number(m[1]) : null;
}

// The year a daily edition belongs to. Normally the publish year in New York.
// An edition finalised the evening before carries tomorrow's number, so Day 1
// published on 31 Dec belongs to the next year, and Day 365 published on 1 Jan
// belongs to the year before.
function yearFor(publishedAt, dayN) {
  const d = new Date(Number(publishedAt));
  const parts = new Intl.DateTimeFormat("en-US", { timeZone: "America/New_York", year: "numeric", month: "numeric", day: "numeric" }).formatToParts(d);
  const get = (t) => Number(parts.find((p) => p.type === t).value);
  const y = get("year"), mo = get("month");
  if (dayN == null) return y;
  if (mo === 12 && dayN <= 7) return y + 1;
  if (mo === 1 && dayN >= 358) return y - 1;
  return y;
}

// Pure: returns a new ledger with new posts appended and missing posts marked.
// posts: live web posts, oldest first (allWebPosts). today: "YYYY-MM-DD".
// Refuses (throws) when the live list looks partial, so a failed fetch can never
// mark the archive removed.
function update(ledger, posts, today) {
  const out = { ...ledger, entries: ledger.entries.map((e) => ({ ...e })) };
  const live = new Map(posts.map((p) => [p.id, p]));
  const liveKnown = out.entries.filter((e) => !e.removed && !live.has(e.id)).length;
  if (out.entries.length && liveKnown > Math.max(5, out.entries.length * 0.1)) {
    throw new Error("live list is missing " + liveKnown + " ledgered posts; refusing to mark them removed");
  }
  const changes = { added: [], removed: [], renamed: [] };
  for (const e of out.entries) {
    const p = live.get(e.id);
    if (!p) {
      if (!e.removed) { e.removed = today; changes.removed.push(e.n); }
      continue;
    }
    if (e.removed) { delete e.removed; }
    if (p.slug !== e.slug) {
      e.oldSlugs = [...(e.oldSlugs || []), e.slug];
      e.slug = p.slug;
      changes.renamed.push(e.n);
    }
  }
  const known = new Set(out.entries.map((e) => e.id));
  let next = out.next || out.entries.reduce((m, e) => Math.max(m, e.n), 0) + 1;
  for (const p of posts) {
    if (!p.id || known.has(p.id)) continue;
    const dayN = dayFromSlug(p.slug);
    const e = { n: next++, id: p.id, slug: p.slug, publishedAt: String(p.publishedAt) };
    if (dayN != null) { e.year = yearFor(p.publishedAt, dayN); e.day = dayN; }
    out.entries.push(e);
    known.add(p.id);
    changes.added.push(e.n);
  }
  out.next = next;
  return { ledger: out, changes };
}

module.exports = { FILE, load, byNumber, byDay, dayFromSlug, yearFor, update };
