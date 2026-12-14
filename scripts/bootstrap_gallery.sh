#!/bin/bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
KIT="$ROOT/_shared/gallery-kit"
TARGET="${1:?usage: bootstrap_gallery.sh <theme/package> <Title> <port>}"
TITLE="${2:?title}"
PORT="${3:-4175}"
DEST="$ROOT/$TARGET"
PKG="$(basename "$TARGET")"
mkdir -p "$DEST"
rsync -a --exclude node_modules "$KIT/site/" "$DEST/site/"
rsync -a "$KIT/scripts/" "$DEST/scripts/"
mkdir -p "$DEST/content/cases" "$DEST/examples" "$DEST/fixtures" "$DEST/research" "$DEST/reports"

cat > "$DEST/package.json" << EOP
{
  "name": "${PKG}-gallery",
  "private": true,
  "version": "0.1.0",
  "scripts": {
    "build:content": "python3 scripts/build_content.py",
    "dev": "npm run build:content && npm --prefix site run dev -- --host 127.0.0.1 --port ${PORT}",
    "build": "npm run build:content && npm --prefix site run build",
    "preview": "npm --prefix site run preview -- --host 127.0.0.1 --port ${PORT}"
  }
}
EOP

python3 - << EOP
import json
from pathlib import Path
dest = Path("$DEST")
meta = {"title": "$TITLE", "package": "$PKG"}
(dest / "content" / "meta.json").write_text(
    json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
)
for name, default in [
    ("taxonomy.json", "[]"),
    ("versions.json", "{}"),
    ("refs.json", "{}"),
]:
    path = dest / "content" / name
    if not path.exists():
        path.write_text(default + "\n", encoding="utf-8")
EOP

echo "bootstrapped $DEST (port $PORT)"
