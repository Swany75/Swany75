#!/usr/bin/env bash
# Render the homelab diagrams (img/homelab/*.mmd) to self-contained SVGs.
# The icons come from Iconify packs (simple-icons + mdi), which GitHub's own Mermaid
# can't load, so the README shows these rendered SVGs instead of raw Mermaid.
set -euo pipefail
cd "$(dirname "$0")/.."
packs=$(mktemp -d)
trap 'rm -rf "$packs"' EXIT
npm --prefix "$packs" install --silent @iconify-json/simple-icons @iconify-json/mdi
icons="$packs/node_modules/@iconify-json"
for f in img/homelab/*.mmd; do
  npx -y @mermaid-js/mermaid-cli -q -i "$f" -o "${f%.mmd}.svg" -c img/homelab/mermaid.json -b '#0b0f14' \
    --iconPacksNamesAndUrls "simple-icons#file://$icons/simple-icons/icons.json" "mdi#file://$icons/mdi/icons.json"
  echo "rendered ${f%.mmd}.svg"
done
