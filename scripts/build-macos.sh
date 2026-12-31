#!/bin/bash
# Builds Crinkle.app on a Mac with Apple silicon: scripts/build-macos.sh [OUTDIR]     (default build)
# Needs macOS 15 or newer, Apple's Command Line Tools and Blood 0.0.22 (~/.blood/bin or PATH). See docs/BUILD.md.
#   ENTRY=app.main        what to build, for example app.demo.main for the window on invented songs
#   VERSION=1.2.3         default: `version` in app/package.blood, else 0.1.0
#   BUILD=42              default: 306 for 0.4.0, otherwise the number of commits, else 1
#   DB=DIR                Blood's store (default .blood-macos)
#   ZIP=1                 also writes OUTDIR/Crinkle-VERSION-macos-arm64.zip
set -euo pipefail

[ "$(uname -sm)" = "Darwin arm64" ] || { echo "build-macos: needs a Mac with Apple silicon" >&2; exit 1; }
xcode-select -p >/dev/null 2>&1 || { echo "build-macos: install the Command Line Tools: xcode-select --install" >&2; exit 1; }
mkdir -p "${1:-$(dirname "$0")/../build}"
OUT=$(cd "${1:-$(dirname "$0")/../build}" && pwd)
cd "$(dirname "$0")/.."
export PATH="$HOME/.blood/bin:$PATH"
command -v blood >/dev/null || { echo "build-macos: no blood on PATH or in ~/.blood/bin" >&2; exit 1; }

VERSION=${VERSION:-$(sed -nE 's/^ *version: *"([0-9.]+)".*/\1/p' app/package.blood | head -1)}
VERSION=${VERSION:-0.1.0}
grep -qF "VERSION: str = \"$(sed -nE 's/^ *version: *"([0-9.]+)".*/\1/p' app/package.blood | head -1)\"" app/launch.blood ||
  { echo "build-macos: app/launch.blood and app/package.blood name different versions" >&2; exit 1; }
if [ "$VERSION" = 0.4.0 ]; then BUILD=${BUILD:-306}; fi
BUILD=${BUILD:-$(git rev-list --count HEAD 2>/dev/null || echo 1)}

# Everything happens beside the old bundle, which is replaced only by a finished one.
work=$(mktemp -d "$OUT/.macos.XXXXXX")
trap 'rm -rf "$work"' EXIT
app=$work/Crinkle.app
mkdir -p "$app/Contents/MacOS" "$app/Contents/Resources"

blood pkg fetch >/dev/null # the packages package.lock names, on a fresh checkout
blood --db "${DB:-.blood-macos}" build "${ENTRY:-app.main}" -o "$app/Contents/MacOS/crinkle"

min=$(vtool -show-build "$app/Contents/MacOS/crinkle" | awk '$1 == "minos" { print $2; exit }')
[ -n "$min" ] || { echo "build-macos: the binary names no minimum macOS" >&2; exit 1; }
sed -e "s/@VERSION@/$VERSION/" -e "s/@BUILD@/$BUILD/" -e "s/@MIN_MACOS@/$min/" packaging/macos/Info.plist.in > "$app/Contents/Info.plist"
plutil -lint -s "$app/Contents/Info.plist"
printf 'APPL????' > "$app/Contents/PkgInfo"

if [ -d app/assets/icon/Crinkle.iconset ]; then
  iconutil -c icns app/assets/icon/Crinkle.iconset -o "$app/Contents/Resources/Crinkle.icns"
else
  plutil -remove CFBundleIconFile "$app/Contents/Info.plist"
fi
if [ -d app/assets/fonts ]; then cp -R app/assets/fonts "$app/Contents/Resources/fonts"; fi
mkdir -p "$app/Contents/Resources/licenses" && cp packaging/licenses/{blood,blood-third-party,unicode}.txt "$app/Contents/Resources/licenses/"
cp LICENSE "$app/Contents/Resources/licenses/crinkle.txt"

# Ad hoc: runs on this Mac. Another Mac asks once, unless the bundle is signed again with a Developer ID and notarised.
xattr -cr "$app"
codesign --force --sign - --timestamp=none "$app"
codesign --verify --strict --deep "$app"

rm -rf "$OUT/Crinkle.app"
mv "$app" "$OUT/Crinkle.app"
if [ -n "${ZIP:-}" ]; then
  rm -f "$OUT/Crinkle-$VERSION-macos-arm64.zip"
  ditto -c -k --keepParent "$OUT/Crinkle.app" "$OUT/Crinkle-$VERSION-macos-arm64.zip"
fi
echo "$OUT/Crinkle.app $VERSION ($BUILD), macOS $min and newer, $(du -sk "$OUT/Crinkle.app" | cut -f1) KB"
