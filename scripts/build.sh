#!/usr/bin/env bash
# Rebuild docs/ (the GitHub Pages site) from the Blood view in blood/src/.
#
# Needs: blood 0.0.28 on PATH, clang + wasm-ld, git, rsync, python3.
# Optional: BLOOD_SRC=/path/to/anomalyco/blood checkout (dev branch) to skip the clone.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BLOOD="${BLOOD:-blood}"
BLOOD_REV="676f2ed4327de9d7175538e877e0c2da864c32f5"
SRC="${BLOOD_SRC:-$ROOT/.build/blood}"
OUT="$ROOT/docs"

if [[ ! -f "$SRC/tools/ui-preview/build.sh" ]]; then
    mkdir -p "$(dirname "$SRC")"
    git clone --quiet --filter=blob:none --sparse https://github.com/anomalyco/blood.git "$SRC"
    git -C "$SRC" sparse-checkout set pkg/ui pkg/verify pkg/abi pkg/color pkg/gpu pkg/motion tools/ui-preview std
fi
if [[ -d "$SRC/.git" ]]; then
    git -C "$SRC" checkout --quiet "$BLOOD_REV"
fi

# The wrapper files in blood/ are the same thin Wasm exports that ui-preview uses.
cp "$ROOT/blood/frame.blood" "$ROOT/blood/package.blood" "$SRC/tools/ui-preview/"

# The view is split into ordered fragments for readability; join them into one module.
mkdir -p "$ROOT/.build" "$OUT"
VIEW="$ROOT/.build/view.blood"
cat "$ROOT"/blood/src/*.blood > "$VIEW"

rm -rf "$OUT"
mkdir -p "$OUT"
BLOOD="$BLOOD" bash "$SRC/tools/ui-preview/build.sh" "$VIEW" "$OUT"

# The stock host only creates plain text inputs. Patch its copy for this page.
python3 "$ROOT/scripts/patch_host.py" "$OUT/host.js"

# Use our own mobile-first HTML shell, favicon, and Pages marker.
cp "$ROOT/site/index.html" "$OUT/index.html"
cp "$ROOT/site/favicon.svg" "$OUT/favicon.svg"
rm -f "$OUT/view.txt"
: > "$OUT/.nojekyll"

echo "Built $OUT ($(du -sh "$OUT" | cut -f1))"
