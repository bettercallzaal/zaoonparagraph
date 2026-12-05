// blog.thezao.com/robots.txt -> allow everything and name the sitemap.
// A missing robots.txt already allows crawling; this file exists to point
// crawlers at /sitemap.xml.
const b = require("./_blog.js");

module.exports = function handler(req, res) {
  res.statusCode = 200;
  res.setHeader("Content-Type", "text/plain; charset=utf-8");
  res.setHeader("Cache-Control", "public, s-maxage=3600, stale-while-revalidate=86400");
  res.end(`User-agent: *\nAllow: /\n\nSitemap: ${b.ORIGIN}/sitemap.xml\n`);
};
