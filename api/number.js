// blog.thezao.com/{n}          -> edition number n (append-only, by post id)
// blog.thezao.com/{year}/{day} -> that year's Day {day} edition
//
// Zaal, 20 Dec 2026: "blog.thezao.com/1 is the first newsletter and so on, so they can
// be used as numbers as well". Relay 02 (ORD-2472): a number is a stable address,
// kept in api/_numbers.json by immutable post id, so a deletion never shifts or
// reuses it. See api/_ledger.js. vercel.json rewrites both shapes here, ahead of the
// slug rule. No Paragraph call is made: the ledger answers on its own.
const b = require("./_blog.js");
const L = require("./_ledger.js");

module.exports = async function handler(req, res, ledgerImpl) {
  const url = new URL(req.url, "http://x");
  const raw = String(url.searchParams.get("n") || "");
  const yRaw = String(url.searchParams.get("y") || "");
  const dRaw = String(url.searchParams.get("d") || "");
  let ledger;
  try {
    ledger = ledgerImpl || L.load();
  } catch (e) {
    return b.send(res, 500, b.notFound("Try again", "The edition numbers could not be read."), "no-store");
  }
  let e = null, label;
  if (yRaw || dRaw) {
    if (!/^20[0-9]{2}$/.test(yRaw) || !/^[1-9][0-9]{0,2}$/.test(dRaw) || Number(dRaw) > 366) {
      return b.send(res, 404, b.notFound(), "public, s-maxage=60");
    }
    e = L.byDay(ledger, Number(yRaw), Number(dRaw));
    label = "Day " + dRaw + " of " + yRaw;
  } else {
    if (!/^[1-9][0-9]{0,4}$/.test(raw)) return b.send(res, 404, b.notFound(), "public, s-maxage=60");
    e = L.byNumber(ledger, Number(raw));
    label = "edition number " + raw;
  }
  if (!e) return b.send(res, 404, b.notFound("Not yet", "There is no " + label + " yet."), "public, s-maxage=300");
  if (e.removed) {
    return b.send(res, 410, b.notFound("No longer available", "This edition was taken down. Its number stays retired and is never given to another edition."), "public, s-maxage=3600");
  }
  res.statusCode = 302;
  res.setHeader("Location", b.ORIGIN + "/" + e.slug);
  res.setHeader("Cache-Control", "public, s-maxage=600, stale-while-revalidate=86400");
  res.end();
};
