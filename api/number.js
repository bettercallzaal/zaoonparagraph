// blog.thezao.com/{n} -> the n-th edition, counting from the first one ever published.
// Zaal, 20 Dec 2026: "blog.thezao.com/1 is the first newsletter and so on, so they can
// be used as numbers as well". vercel.json rewrites /:n (digits only) here, ahead of
// the slug rule.
//
// Counted: every post that has a web page (publishOnline is not false), oldest first.
// Newsletter-only posts have no page, so they get no number. A number is a redirect,
// not a permanent address: if an edition is ever removed, later numbers shift, so the
// slug stays the canonical link.
const b = require("./_blog.js");

module.exports = async function handler(req, res, fetchImpl) {
  const url = new URL(req.url, "http://x");
  const raw = String(url.searchParams.get("n") || "");
  if (!/^[1-9][0-9]{0,4}$/.test(raw)) return b.send(res, 404, b.notFound(), "public, s-maxage=60");
  const n = Number(raw);
  let posts;
  try {
    posts = await b.allWebPosts(fetchImpl);
  } catch (e) {
    return b.send(res, 502, b.notFound("Try again", "Paragraph did not answer. Reload in a minute."), "no-store");
  }
  const p = posts[n - 1];
  if (!p) return b.send(res, 404, b.notFound("Not yet", "There is no edition number " + n + " yet."), "public, s-maxage=300");
  res.statusCode = 302;
  res.setHeader("Location", b.ORIGIN + "/" + p.slug);
  res.setHeader("Cache-Control", "public, s-maxage=600, stale-while-revalidate=86400");
  res.end();
};
