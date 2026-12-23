#!/usr/bin/env bash
# Regenerates the self-hosted Japanese font subset used by the site.
#
# Usage: ./scripts/subset-jp-font.sh
# Requires: python3, fonttools (with brotli support for WOFF2), curl
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
FONT_SOURCE_URL="https://raw.githubusercontent.com/google/fonts/main/ofl/notosansjp/NotoSansJP%5Bwght%5D.ttf"
OUT_DIR="$ROOT/static/fonts"
OUT_FONT="$OUT_DIR/noto-sans-jp-subset.woff2"
CSS_FILE="$ROOT/assets/css/custom.css"
TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT

if ! command -v pyftsubset >/dev/null 2>&1; then
  echo "error: pyftsubset not found. Install it with: pip install fonttools brotli" >&2
  exit 1
fi

echo "Downloading Noto Sans JP variable font..."
curl -fsSL "$FONT_SOURCE_URL" -o "$TMP_DIR/NotoSansJP.ttf"

echo "Collecting Japanese characters from content/..."
python3 - "$ROOT" "$TMP_DIR" <<'PY'
import pathlib
import sys

root = pathlib.Path(sys.argv[1])
tmp = pathlib.Path(sys.argv[2])
content = root / "content"

chars = set()
for path in sorted(content.rglob("*.md")):
    for ch in path.read_text(encoding="utf-8"):
        cp = ord(ch)
        if (
            0x3000 <= cp <= 0x30FF   # CJK punctuation, hiragana, katakana
            or 0x3400 <= cp <= 0x4DBF  # CJK extension A
            or 0x4E00 <= cp <= 0x9FFF  # CJK unified ideographs
            or 0xFF00 <= cp <= 0xFFEF  # fullwidth/halfwidth forms
        ):
            chars.add(ch)

if not chars:
    raise SystemExit("error: no Japanese characters found in content/")

chars = sorted(chars)
(tmp / "chars.txt").write_text("".join(chars), encoding="utf-8")
(tmp / "unicode-range.txt").write_text(
    ", ".join(f"U+{ord(ch):04X}" for ch in chars), encoding="utf-8"
)
print(f"Found {len(chars)} unique Japanese characters.")
PY

echo "Subsetting font..."
mkdir -p "$OUT_DIR"
pyftsubset "$TMP_DIR/NotoSansJP.ttf" \
  --text-file="$TMP_DIR/chars.txt" \
  --flavor=woff2 \
  --output-file="$TMP_DIR/noto-sans-jp-subset.woff2" \
  --layout-features='*' \
  --no-hinting

mv "$TMP_DIR/noto-sans-jp-subset.woff2" "$OUT_FONT"

echo "Updating unicode-range in assets/css/custom.css..."
python3 - "$CSS_FILE" "$TMP_DIR/unicode-range.txt" <<'PY'
import pathlib
import re
import sys

css_path = pathlib.Path(sys.argv[1])
unicode_range = pathlib.Path(sys.argv[2]).read_text(encoding="utf-8").strip()
css = css_path.read_text(encoding="utf-8")
pattern = re.compile(
    r"(/\* jp-subset:start \*/).*?(/\* jp-subset:end \*/)", re.DOTALL
)
replacement = (
    "/* jp-subset:start */\n"
    f"  unicode-range: {unicode_range};\n"
    "  /* jp-subset:end */"
)
new_css, count = pattern.subn(lambda _m: replacement, css, count=1)
if count != 1:
    raise SystemExit(
        "error: jp-subset markers not found in assets/css/custom.css"
    )
css_path.write_text(new_css, encoding="utf-8")
PY

echo "Done: $OUT_FONT ($(du -h "$OUT_FONT" | cut -f1))"
