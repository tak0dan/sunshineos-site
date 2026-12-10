#!/bin/sh
# Downloads the latest Sunshine OS ISO straight from GitHub (no Cloudflare), joins its parts and checks it.
#   sh sunshineos-download.sh [folder]      run it again after a broken connection: it continues where it stopped
set -eu
LIST=${SUNSHINE_LIST:-https://tak0dan.github.io/sunshineos-site/download/latest.txt}
cd "${1:-.}"
command -v curl >/dev/null || { echo "curl is needed" >&2; exit 1; }

list=$(curl -fsSL "$LIST")
file=$(printf '%s\n' "$list" | awk '$1 == "file" { print $2 }')
want=$(printf '%s\n' "$list" | awk '$1 == "sha256" { print $2 }')
urls=$(printf '%s\n' "$list" | awk '$1 == "part" { print $2 }')
check() { [ "$(sha256sum "$1" | cut -d' ' -f1)" = "$want" ]; }
[ -f "$file" ] && check "$file" && { echo "$file is already here and complete."; exit 0; }

parts=
for url in $urls; do
  part=${url##*/}
  parts="$parts $part"
  echo "Downloading $part"
  # a part that is already whole makes the server answer 416: that is fine, the checksum below decides
  curl -fL --retry 5 -C - -o "$part" "$url" || [ -s "$part" ]
done
echo "Joining and checking..."
cat $parts > "$file"
if check "$file"; then
  rm -f $parts
  echo "Done: $PWD/$file"
else
  rm -f "$file"
  echo "The checksum does not match. Run the script again; if it still fails, delete the .part files first." >&2
  exit 1
fi
