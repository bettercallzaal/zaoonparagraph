// Update the append-only edition-number ledger (api/_numbers.json) from the live
// public post list. Dry run by default; --write saves it.
//   node automation/number-ledger.js           # show what would change
//   node automation/number-ledger.js --write   # append new posts, mark removed ones
// Never renumbers, never deletes an entry, never reuses a number. See api/_ledger.js.
const fs = require("fs");
const path = require("path");
const b = require(path.join(__dirname, "..", "api", "_blog.js"));
const L = require(path.join(__dirname, "..", "api", "_ledger.js"));

(async () => {
  const write = process.argv.includes("--write");
  const ledger = fs.existsSync(L.FILE) ? L.load() : { next: 1, entries: [] };
  const posts = await b.allWebPosts();
  const today = new Date().toISOString().slice(0, 10);
  const { ledger: out, changes } = L.update(ledger, posts, today);
  console.log("live web posts: " + posts.length + ", ledger entries: " + out.entries.length + ", next: " + out.next);
  console.log("added: " + (changes.added.join(",") || "none"));
  console.log("removed: " + (changes.removed.join(",") || "none"));
  console.log("renamed: " + (changes.renamed.join(",") || "none"));
  const seen = new Map();
  for (const e of out.entries) {
    if (e.day == null) continue;
    const k = e.year + "/" + e.day;
    if (seen.has(k)) console.log("same day twice: /" + k + " -> #" + seen.get(k) + " (served) and #" + e.n);
    else seen.set(k, e.n);
  }
  if (write) {
    const body = JSON.stringify(out, null, 0).replace(/\},\{/g, "},\n{").replace('"entries":[{', '"entries":[\n{');
    fs.writeFileSync(L.FILE, body + "\n");
    console.log("wrote " + L.FILE);
  } else console.log("dry run; add --write to save");
})().catch((e) => { console.error("FAILED: " + e.message); process.exit(1); });
