#!/bin/bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

echo ">> Generating sprites..."
python3 scripts/generate_sprites.py

# Touch Mimi sprites so SPM resource copy cannot keep stale AI frames.
find ZhaocaiMi/Resources/Sprites/Mimi -name '*.png' -exec touch {} +

echo ">> Building release binary..."
rm -rf .build/release/ZhaocaiMi_ZhaocaiMi.bundle .build/arm64-apple-macosx/release/ZhaocaiMi_ZhaocaiMi.bundle
swift build -c release

BIN="$ROOT/.build/release/ZhaocaiMi"
BUNDLE="$ROOT/.build/release/ZhaocaiMi_ZhaocaiMi.bundle"
APP="$ROOT/dist/招财咪.app"
CONTENTS="$APP/Contents"
MACOS="$CONTENTS/MacOS"
RES="$CONTENTS/Resources"

# Ensure SPM resource bundle matches latest on-disk sprites (avoids stale AI sad/happy).
if [ -d "$BUNDLE/Sprites" ]; then
  rm -rf "$BUNDLE/Sprites/Mimi" "$BUNDLE/Sprites/Yiyi"
  cp -R ZhaocaiMi/Resources/Sprites/Mimi "$BUNDLE/Sprites/"
  cp -R ZhaocaiMi/Resources/Sprites/Yiyi "$BUNDLE/Sprites/"
fi

rm -rf "$APP"
mkdir -p "$MACOS" "$RES"

cp "$BIN" "$MACOS/招财咪"

if [ -d "$BUNDLE" ]; then
  cp -R "$BUNDLE" "$MACOS/"
fi

cp ZhaocaiMi/Info.plist "$CONTENTS/Info.plist"

# Fix Info.plist executable name
/usr/libexec/PlistBuddy -c "Set :CFBundleExecutable 招财咪" "$CONTENTS/Info.plist" 2>/dev/null || true

# Copy sprite resources preserving folder structure
mkdir -p "$RES/Sprites"
cp -R ZhaocaiMi/Resources/Sprites/Mimi "$RES/Sprites/"
cp -R ZhaocaiMi/Resources/Sprites/Yiyi "$RES/Sprites/"

echo ">> Built: $APP"
echo ">> Run: open \"$APP\""
