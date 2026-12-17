#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
for path in src tests third_party assets; do
  if [[ -e "$path" ]]; then echo "Preserve existing $path. Use a fresh directory." >&2; exit 1; fi
done
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
rev=e6529b3a5feb83b5026b3a296cd40463f4680f6e
git init -q "$tmp"
git -C "$tmp" fetch --depth=1 https://github.com/chrisjones77/river-keepers.git "$rev"
git -C "$tmp" archive "$rev" src tests third_party assets/voices/README.md | tar -xf -
