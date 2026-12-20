// Tests for the blog.thezao.com pages in api/. Offline by default, with a fake
// Paragraph API; LIVE=1 also renders a real edition from the public API.
//   node automation/test-blog.js
const path = require("path");
const post = require(path.join(__dirname, "..", "api", "post.js"));
const editions = require(path.join(__dirname, "..", "api", "editions.js"));
const b = require(path.join(__dirname, "..", "api", "_blog.js"));
const sitemap = require(path.join(__dirname, "..", "api", "sitemap.js"));
const robots = require(path.join(__dirname, "..", "api", "robots.js"));
const number = require(path.join(__dirname, "..", "api", "number.js"));

let fails = 0, n = 0;
function check(name, got, want) {
  n++;
  if (got === want) console.log("PASS  " + name);
  else { fails++; console.log("FAIL  " + name + "\n      got:  " + JSON.stringify(got) + "\n      want: " + JSON.stringify(want)); }
}
function fakeRes() {
  return { headers: {}, statusCode: 0, body: "", setHeader(k, v) { this.headers[k.toLowerCase()] = v; }, end(s) { this.body = s; } };
}
function fakeFetch(map) {
  return async (url) => {
    const hit = Object.keys(map).find((k) => url.includes(k));
    if (!hit) return { ok: false, status: 404, json: async () => ({}) };
    const v = map[hit];
    if (v === 500) return { ok: false, status: 500, json: async () => ({}) };
    return { ok: true, status: 200, json: async () => v };
  };
}

const POST = {
  title: "Year of the ZABAL - Day 1 <x>",
  subtitle: "A subtitle",
  slug: "year-of-the-zabal-day-1",
  publishedAt: "1794274688937",
  imageUrl: "https://storage.googleapis.com/papyrus_images/a.png",
  publishOnline: true,
  staticHtml: '<p>zm</p><script>alert(1)</script><p onclick="x()">hi</p><a href="javascript:alert(1)">bad</a><iframe src="https://evil.example/x"></iframe><iframe src="https://www.youtube-nocookie.com/embed/abc"></iframe><link rel="stylesheet" href="https://x">',
};

(async () => {
  let r = fakeRes();
  await post({ url: "/api/post?slug=year-of-the-zabal-day-1" }, r, fakeFetch({ "/posts/slug/year-of-the-zabal-day-1": POST }));
  check("post renders 200", r.statusCode, 200);
  check("title escaped", r.body.includes("Day 1 &lt;x&gt;"), true);
  check("canonical on the blog host", r.body.includes('<link rel="canonical" href="https://blog.thezao.com/year-of-the-zabal-day-1">'), true);
  check("og image is the cover", r.body.includes('property="og:image" content="https://storage.googleapis.com/papyrus_images/a.png"'), true);
  check("no script survives", /<script>alert/i.test(r.body), false);
  check("no inline handler survives", /onclick=/i.test(r.body), false);
  check("no javascript: link survives", /javascript:/i.test(r.body), false);
  check("other iframe hosts dropped", r.body.includes("evil.example"), false);
  check("youtube-nocookie iframe kept", r.body.includes("youtube-nocookie.com/embed/abc"), true);
  check("body stylesheet link dropped", r.body.includes('href="https://x"'), false);
  check("subscribe goes to Paragraph", r.body.includes("https://paragraph.com/@thezao/subscribe"), true);
  check("cached at the edge", r.headers["cache-control"].includes("s-maxage=300"), true);

  r = fakeRes();
  await post({ url: "/api/post?slug=no-such-post" }, r, fakeFetch({}));
  check("unknown slug is 404", r.statusCode, 404);

  r = fakeRes();
  await post({ url: "/api/post?slug=..%2Fetc" }, r, fakeFetch({}));
  check("bad slug is 404 without a fetch", r.statusCode, 404);

  r = fakeRes();
  await post({ url: "/api/post?slug=email-only" }, r, fakeFetch({ "/posts/slug/email-only": Object.assign({}, POST, { publishOnline: false }) }));
  check("newsletter-only post is 404", r.statusCode, 404);

  r = fakeRes();
  await post({ url: "/api/post?slug=year-of-the-zabal-day-1" }, r, fakeFetch({ "/posts/slug/": 500 }));
  check("API down is 502, not cached", [r.statusCode, r.headers["cache-control"]].join(" "), "502 no-store");

  const LIST = { items: [POST, Object.assign({}, POST, { slug: "hidden", publishOnline: false })], pagination: { cursor: "abc123", hasMore: true } };
  r = fakeRes();
  await editions({ url: "/api/editions" }, r, fakeFetch({ "/posts?limit=30": LIST }));
  check("editions renders 200", r.statusCode, 200);
  check("editions links to the blog host", r.body.includes('href="https://blog.thezao.com/year-of-the-zabal-day-1"'), true);
  check("editions hides newsletter-only posts", r.body.includes("/hidden"), false);
  check("editions has an older link", r.body.includes("/editions?cursor=abc123"), true);
  check("editions share card uses the newest cover", r.body.includes('property="og:image" content="https://storage.googleapis.com/papyrus_images/a.png"'), true);
  check("editions shows each cover as a thumbnail", r.body.includes('<img class="thumb" src="https://storage.googleapis.com/papyrus_images/a.png"'), true);
  r = fakeRes();
  const NOIMG = { items: [Object.assign({}, POST, { imageUrl: "javascript:alert(1)" }), Object.assign({}, POST, { slug: "no-cover", imageUrl: null })] };
  await editions({ url: "/api/editions" }, r, fakeFetch({ "/posts?limit=30": NOIMG }));
  check("editions drops a non-https or missing cover", r.body.includes('class="thumb"'), false);
  check("editions still lists a post with no cover", r.body.includes("/no-cover"), true);

  r = fakeRes();
  await editions({ url: "/api/editions?cursor=%3Cx%3E" }, r, fakeFetch({}));
  check("bad cursor is 400", r.statusCode, 400);

  // sitemap.xml: walks every page of the post list, skips email-only and bad slugs
  const PAGES = {
    "": { items: [{ slug: "day-2", updatedAt: "1794274688937", publishOnline: true }, { slug: "email-only", publishOnline: false }, { slug: "Bad Slug<", publishOnline: true }], pagination: { hasMore: true, cursor: "c2" } },
    c2: { items: [{ slug: "day-1", publishedAt: "1794188288937" }], pagination: { hasMore: false } },
  };
  const seen = [];
  const pagedFetch = async (url) => {
    seen.push(url);
    const c = (url.match(/cursor=([^&]+)/) || [])[1] || "";
    return { ok: true, status: 200, json: async () => PAGES[c] || { items: [] } };
  };
  r = fakeRes();
  await sitemap({ url: "/api/sitemap" }, r, pagedFetch);
  check("sitemap is 200", r.statusCode, 200);
  check("sitemap is xml", r.headers["content-type"], "application/xml; charset=utf-8");
  check("sitemap asks for 100 a page", seen[0].includes("limit=100"), true);
  check("sitemap fetched both pages", seen.length, 2);
  check("sitemap lists page 1 with lastmod", r.body.includes("<url><loc>https://blog.thezao.com/day-2</loc><lastmod>2026-11-10T"), true);
  check("sitemap lists page 2", r.body.includes("<loc>https://blog.thezao.com/day-1</loc>"), true);
  check("sitemap lists /editions", r.body.includes("<loc>https://blog.thezao.com/editions</loc>"), true);
  check("sitemap skips email-only", r.body.includes("email-only"), false);
  check("sitemap skips a bad slug", r.body.includes("Bad Slug"), false);
  check("sitemap url count", (r.body.match(/<url>/g) || []).length, 3);
  r = fakeRes();
  let calls = 0;
  await sitemap({ url: "/api/sitemap" }, r, async () => { calls++; return { ok: true, status: 200, json: async () => ({ items: [{ slug: "a" }], pagination: { hasMore: true, cursor: "same" } }) }; });
  check("sitemap stops on a repeated cursor", calls, 2);
  r = fakeRes();
  await sitemap({ url: "/api/sitemap" }, r, fakeFetch({ "/posts?": 500 }));
  check("sitemap api error is 502", r.statusCode, 502);
  check("sitemap error is not cached", r.headers["cache-control"], "no-store");
  check("sitemap error has no urlset", r.body.includes("<urlset"), false);
  r = fakeRes();
  await editions({ url: "/api/editions" }, r, async (url) => { seen.push(url); return { ok: true, status: 200, json: async () => ({ items: [] }) }; });
  check("editions still asks for 30 a page", seen[seen.length - 1].includes("limit=30"), true);

  r = fakeRes();
  await sitemap({ url: "/api/sitemap" }, r, async () => ({ ok: true, status: 200, json: async () => ({ items: [] }) }));
  check("sitemap with no posts is 200", r.statusCode, 200);
  check("sitemap with no posts lists only /editions", (r.body.match(/<url>/g) || []).length, 1);

  r = fakeRes();
  robots({ url: "/api/robots" }, r);
  check("robots is 200 text", r.statusCode + " " + r.headers["content-type"], "200 text/plain; charset=utf-8");
  check("robots allows all", r.body.includes("User-agent: *\nAllow: /\n"), true);
  check("robots names the sitemap", r.body.includes("Sitemap: https://blog.thezao.com/sitemap.xml"), true);

  // What Vercel uploads: .vercelignore is an allowlist, so every top-level
  // entry in the repo is served only if it is on the list. A new folder of
  // drafts or research added later stays off the blog domain by default.
  const fs = require("fs");
  const root = path.join(__dirname, "..");
  const rules = fs.readFileSync(path.join(root, ".vercelignore"), "utf8")
    .split(/\r?\n/).map((s) => s.trim()).filter((s) => s && !s.startsWith("#"));
  function served(top) {
    let ignored = false;
    for (const rule of rules) {
      if (rule === "/*") ignored = true;
      else if (rule === "!/" + top) ignored = false;
      else if (rule.replace(/^\//, "").replace(/\/$/, "") === top) ignored = true;
    }
    return !ignored;
  }
  const ALLOWED = ["api", "index.html", "scripts", "vercel.json"];
  const tops = fs.readdirSync(root).filter((t) => t !== ".git").sort();
  check("vercelignore serves exactly the site files", tops.filter(served).join(","), ALLOWED.filter((t) => tops.includes(t)).join(","));
  for (const t of ["drafts", "research", "published", "docs", "automation", "templates", "CLAUDE.md", "README.md", "wavewarz", "dashboard"]) {
    check("vercelignore keeps " + t + " off the blog", served(t), false);
  }
  const ignoreSh = fs.readFileSync(path.join(root, "scripts", "vercel-ignore.sh"), "utf8");
  const buildPaths = (ignoreSh.match(/BUILD_PATHS=\(([\s\S]*?)\r?\n\)/) || [])[1] || "";
  check("a change to .vercelignore deploys (it is a build path)", /(^|\s)\.vercelignore(\s|$)/.test(buildPaths), true);

  // Numbered editions: /1 is the first edition ever published, counted oldest first.
  const P = (slug, t, extra) => Object.assign({ slug, publishedAt: String(t), publishOnline: true }, extra || {});
  const PAGE1 = { items: [P("day-3", 3000), P("email-only", 2500, { publishOnline: false }), P("day-2", 2000)], pagination: { cursor: "c2", hasMore: true } };
  const PAGE2 = { items: [P("day-1", 1000)], pagination: { hasMore: false } };
  const numFetch = async (url) => ({ ok: true, status: 200, json: async () => (url.includes("cursor=c2") ? PAGE2 : PAGE1) });
  r = fakeRes();
  await number({ url: "/api/number?n=1" }, r, numFetch);
  check("/1 redirects to the oldest edition", [r.statusCode, r.headers["location"]].join(" "), "302 https://blog.thezao.com/day-1");
  r = fakeRes();
  await number({ url: "/api/number?n=3" }, r, numFetch);
  check("/3 skips the newsletter-only post", r.headers["location"], "https://blog.thezao.com/day-3");
  r = fakeRes();
  await number({ url: "/api/number?n=4" }, r, numFetch);
  check("a number past the newest is 404", r.statusCode, 404);
  for (const bad of ["0", "01", "abc", "123456"]) {
    r = fakeRes();
    await number({ url: "/api/number?n=" + bad }, r, async () => { throw new Error("must not fetch"); });
    check("bad number " + bad + " is 404 without a fetch", r.statusCode, 404);
  }
  r = fakeRes();
  await number({ url: "/api/number?n=1" }, r, async (url) => (url.includes("cursor=c2") ? { ok: false, status: 500, json: async () => ({}) } : { ok: true, status: 200, json: async () => PAGE1 }));
  check("a failed page is 502, never a wrong redirect", [r.statusCode, r.headers["cache-control"]].join(" "), "502 no-store");
  const vj = JSON.parse(require("fs").readFileSync(path.join(__dirname, "..", "vercel.json"), "utf8"));
  const srcs = vj.rewrites.map((x) => x.source);
  check("the number rule comes before the slug rule", srcs.indexOf("/:n([0-9]+)") > -1 && srcs.indexOf("/:n([0-9]+)") < srcs.findIndex((x) => x.startsWith("/:slug")), true);

  if (process.env.LIVE === "1") {
    const d = await fetch("https://blog.thezao.com/drafts/2026-12-01-day-335.md", { redirect: "manual" });
    check("LIVE a committed draft is not served", d.status, 404);
    const c = await fetch("https://blog.thezao.com/CLAUDE.md", { redirect: "manual" });
    check("LIVE CLAUDE.md is not served", c.status, 404);
    r = fakeRes();
    await sitemap({ url: "/api/sitemap" }, r);
    check("LIVE sitemap is 200", r.statusCode, 200);
    check("LIVE sitemap has over 300 urls", (r.body.match(/<url>/g) || []).length > 300, true);
    check("LIVE sitemap lists Day 313", r.body.includes("<loc>https://blog.thezao.com/year-of-the-zabal-day-313</loc>"), true);
    r = fakeRes();
    await post({ url: "/api/post?slug=year-of-the-zabal-day-313" }, r);
    check("LIVE Day 313 renders 200", r.statusCode, 200);
    check("LIVE Day 313 carries its text", r.body.includes("minimum of 4"), true);
    r = fakeRes();
    await editions({ url: "/api/editions" }, r);
    check("LIVE editions lists Day 313", r.body.includes("year-of-the-zabal-day-313"), true);
    r = fakeRes();
    await number({ url: "/api/number?n=1" }, r);
    check("LIVE /1 redirects to an edition", r.statusCode, 302);
    console.log("      /1 -> " + r.headers["location"]);
  }

  console.log("\n" + (n - fails) + " of " + n + " passed");
  process.exit(fails ? 1 : 0);
})();
