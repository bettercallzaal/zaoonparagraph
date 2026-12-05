// blog.thezao.com/sitemap.xml -> every Web Article, newest first, plus /editions.
// Why: the blog host had no sitemap (404 on 5 Dec 2026, ORD-1540), so a crawler
// could only find editions by walking the /editions pages. Walks Paragraph's
// public post list 100 at a time (the API's maximum page size).
const b = require("./_blog.js");

const MAX_PAGES = 50; // 5,000 editions; a stop so a bad cursor cannot loop forever

function iso(ms) {
  const n = Number(ms);
  return n ? new Date(n).toISOString() : "";
}

module.exports = async function handler(req, res, fetchImpl) {
  const urls = [];
  let cursor = null;
  try {
    for (let i = 0; i < MAX_PAGES; i++) {
      const data = (await b.listPosts(cursor, fetchImpl, 100)) || {};
      for (const p of data.items || []) {
        if (p && b.SLUG.test(p.slug || "") && p.publishOnline !== false) urls.push({ slug: p.slug, mod: iso(p.updatedAt || p.publishedAt) });
      }
      const pg = data.pagination || {};
      if (!pg.hasMore || !pg.cursor || pg.cursor === cursor) break;
      cursor = pg.cursor;
    }
  } catch (e) {
    // A partial sitemap would tell a crawler the missing editions are gone.
    res.statusCode = 502;
    res.setHeader("Content-Type", "text/plain; charset=utf-8");
    res.setHeader("Cache-Control", "no-store");
    return res.end("Paragraph did not answer. Try again in a minute.\n");
  }
  const rows = urls
    .map((u) => `<url><loc>${b.ORIGIN}/${b.esc(u.slug)}</loc>${u.mod ? `<lastmod>${u.mod}</lastmod>` : ""}</url>`)
    .join("\n");
  res.statusCode = 200;
  res.setHeader("Content-Type", "application/xml; charset=utf-8");
  res.setHeader("Cache-Control", "public, s-maxage=3600, stale-while-revalidate=86400");
  res.end(`<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
<url><loc>${b.ORIGIN}/editions</loc></url>
${rows}
</urlset>
`);
};
