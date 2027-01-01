#!/usr/bin/env bash
# check-links.sh must never pass a file it did not read. Offline: no link is fetched.
set -u
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
mkdir "$TMP/bin"; printf '#!/usr/bin/env bash\nprintf 200\n' > "$TMP/bin/curl"; chmod +x "$TMP/bin/curl"
export PATH="$TMP/bin:$PATH"
printf 'zm\n\n[a](https://example.com/a)\n' > "$TMP/one.md"; printf 'zm\n' > "$TMP/none.md"
BAD=0
t() { # name, folder, argument, wanted exit, wanted text
  out="$(cd "$2" && bash "$HERE/check-links.sh" "$3" 2>&1)"; rc=$?
  if [ "$rc" = "$4" ] && [[ "$out" == *"$5"* ]]; then echo "ok    $1"; else echo "WRONG $1 (exit $rc): $out"; BAD=1; fi
}
t "full path"                  /           "$TMP/one.md"  0 "1 links checked, 0 dead."
t "path from another folder"   "$TMP"      one.md         0 "1 links checked, 0 dead."
t "path from the repo"         "$TMP"      docs/glossary.md 0 "links checked, 0 dead."
t "file with no links"         "$TMP"      none.md        0 "No links found."
t "missing file is refused"    "$TMP"      missing.md     2 "CANNOT CHECK"
t "a folder is refused"        /           "$TMP"         2 "CANNOT CHECK"
exit $BAD
