#!/bin/bash
# Builds Chillifries for Linux on x86-64: scripts/build-linux.sh [OUTDIR]     (default build)
# Writes OUTDIR/chillifries-linux/{bin,lib,share}, which runs from any folder or copied into /usr or ~/.local.
# Needs Blood 0.0.22, git, clang, binutils and the headers named in docs/BUILD.md. No root.
#   ENTRY=app.main        what to build, for example app.demo.main for the window on invented songs
#   VERSION=1.2.3         default: `version` in app/package.blood, else 0.1.0
#   WGPU=DIR              folder with include/webgpu and lib/libwgpu_native.so (default: what build-wgpu.sh made)
#   DEV=DIR               prefix with the development headers and libraries (default /usr)
#   CLANG=PATH            default: clang in DEV/bin or on PATH
#   DB=DIR                Blood's store (default .blood-linux)
#   TAR=1                 also writes OUTDIR/chillifries-VERSION-linux-x86_64.tar.gz
set -euo pipefail
die() { echo "build-linux: $*" >&2; exit 1; }

[ "$(uname -sm)" = "Linux x86_64" ] || die "needs Linux on x86-64"
mkdir -p "${1:-$(dirname "$0")/../build}"
OUT=$(cd "${1:-$(dirname "$0")/../build}" && pwd)
cd "$(dirname "$0")/.."

# A toolchain unpacked into the home folder, for machines where nobody may install packages.
home=$HOME/.local/share/chillifries-toolchain
if [ -z "${DEV:-}" ] && [ -d "$home/root/usr/include" ]; then DEV=$home/root/usr; fi
DEV=${DEV:-/usr}
export PATH="$HOME/.blood/bin:$home/bin:$PATH"
command -v blood >/dev/null || die "no blood on PATH or in ~/.blood/bin"
command -v git >/dev/null || die "no git, which Blood fetches its packages with"
if [ -z "${CLANG:-}" ]; then CLANG=$DEV/bin/clang; [ -x "$CLANG" ] || CLANG=$(command -v clang) || die "no clang"; fi
OBJCOPY=$(command -v objcopy) && command -v objdump >/dev/null || die "no objcopy and objdump: install binutils"
for d in "${WGPU:-build/wgpu-lean}" "$home/wgpu-lean" "$home/wgpu"; do
  if [ -f "$d/lib/libwgpu_native.so" ] && [ -f "$d/include/webgpu/wgpu.h" ]; then found=$(cd "$d" && pwd); break; fi
  [ -z "${WGPU:-}" ] || die "$WGPU has no lib/libwgpu_native.so or include/webgpu/wgpu.h"
done
WGPU=${found:-}
[ -n "$WGPU" ] || die "no wgpu-native: run scripts/build-wgpu.sh first, or set WGPU"
for h in wayland-client.h xkbcommon/xkbcommon.h xcb/randr.h harfbuzz/hb.h fontconfig/fontconfig.h freetype2/ft2build.h alsa/asoundlib.h; do
  [ -f "$DEV/include/$h" ] || die "$DEV/include/$h is missing, see docs/BUILD.md"
done

VERSION=${VERSION:-$(sed -nE 's/^ *version: *"([0-9.]+)".*/\1/p' app/package.blood | head -1)}
VERSION=${VERSION:-0.1.0}
DB=${DB:-.blood-linux}
mkdir -p "$DB"
DB=$(cd "$DB" && pwd)

# Blood trusts C headers only from the system or from the compiler's own prefix, so the compiler gets a prefix of its own.
cc=$DB/cc
rm -rf "$cc"
mkdir -p "$cc/bin" "$cc/include" "$cc/lib"
if [ "$DEV" != /usr ]; then cp -R "$DEV/include/." "$cc/include/"; fi
cp -R "$WGPU/include/webgpu" "$cc/include/"
libs=$DEV/lib64
for d in "$DEV/lib/x86_64-linux-gnu" "$DEV/lib"; do [ -e "$libs/libxkbcommon.so" ] || libs=$d; done
[ -e "$libs/libxkbcommon.so" ] || die "no libxkbcommon.so under $DEV"
# A clang outside the system may need the libraries it came with.
run_with=$([ "$DEV" = /usr ] || echo "$libs")
if [ "$DEV" != /usr ]; then
  ln -s "$(dirname "$(LD_LIBRARY_PATH=$libs "$CLANG" -print-resource-dir)")" "$cc/lib/clang"
fi
{
  printf '#!/bin/bash\nCLANG=%q OBJCOPY=%q WGPU=%q LIBS=%q DEV=%q RUN_WITH=%q\n' "$CLANG" "$OBJCOPY" "$WGPU" "$libs" "$DEV" "$run_with"
  cat <<'WRAPPER'
here=$(dirname "$(dirname "$(readlink -f "$0")")")
if [ -n "$RUN_WITH" ]; then export LD_LIBRARY_PATH=$RUN_WITH${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}; fi
link=1 args=() object='' last=''
for a in "$@"; do
  if [ "$last" = -o ]; then object=$a; fi
  last=$a
  case $a in
    -c|-S|-E|-M|-MM|-fsyntax-only|-v|--version|-print*|-\#\#\#|-dump*) link= ;;
    -Wl,-rpath,*) continue ;;
  esac
  args+=("$a")
done
if [ -n "$link" ]; then
  exec "$CLANG" -L"$WGPU/lib" -L"$LIBS" -Wl,-rpath,'$ORIGIN/../lib/chillifries' \
    -Wl,--no-as-needed -lwayland-client -lxkbcommon -lxcb -lxcb-randr -lwgpu_native -lharfbuzz -lfontconfig -lfreetype -Wl,--as-needed "${args[@]}"
fi
# `ui` names its libraries with inline assembly, which Blood refuses in a package from outside. They are named above instead.
inc=$DEV/include; [ "$DEV" = /usr ] || inc=$here/include
"$CLANG" -U__ELF__ -DUI_LINUX_HAS_WGPU=1 -I"$here/include" -I"$inc/freetype2" -I"$inc/harfbuzz" "${args[@]}" || exit
# New headers send strtol to a name that only glibc 2.38 has. The old name reads the same numbers.
case " $* " in *" -c "*) if [ -f "$object" ]; then exec "$OBJCOPY" --redefine-sym __isoc23_strtol=strtol "$object"; fi ;; esac
WRAPPER
} > "$cc/bin/cc"
chmod +x "$cc/bin/cc"

# The new tree grows beside the old one and replaces it only when it is whole.
work=$(mktemp -d "$OUT/.linux.XXXXXX")
trap 'rm -rf "$work"' EXIT
tree=$work/chillifries-linux
mkdir -p "$tree/bin" "$tree/lib/chillifries" "$tree/share/chillifries" "$tree/share/licenses/chillifries"

blood pkg fetch >/dev/null # the packages package.lock names, on a fresh checkout
BLOOD_CC=$cc/bin/cc blood --db "$DB" build "${ENTRY:-app.main}" -o "$tree/bin/chillifries"

install -m755 "$WGPU/lib/libwgpu_native.so" "$tree/lib/chillifries/"
if [ -d "$WGPU/licenses" ]; then cp -R "$WGPU/licenses" "$tree/share/licenses/chillifries/wgpu-native"; fi
install -Dm644 -t "$tree/share/applications" packaging/linux/chillifries.desktop
install -Dm644 -t "$tree/share/metainfo" packaging/linux/com.chillifries.player.metainfo.xml
if [ -d app/assets/icon/hicolor ]; then mkdir -p "$tree/share/icons"; cp -R app/assets/icon/hicolor "$tree/share/icons/"; fi
if [ -d app/assets/fonts ]; then cp -R app/assets/fonts "$tree/share/chillifries/fonts"; fi
if command -v desktop-file-validate >/dev/null; then desktop-file-validate "$tree/share/applications/chillifries.desktop"; fi

# Nothing in the result may point back at this machine.
dyn=$(objdump -p "$tree/bin/chillifries")
[ "$(awk '$1 == "RUNPATH" || $1 == "RPATH" { print $2 }' <<<"$dyn")" = '$ORIGIN/../lib/chillifries' ] || die "the binary has another library path: $(grep -E 'R(UN)?PATH' <<<"$dyn")"
awk '$1 == "NEEDED" { print $2 }' <<<"$dyn" | grep -qx libwgpu_native.so || die "the binary does not ask for libwgpu_native.so by name"
glibc=$(cat <(objdump -T "$tree/bin/chillifries") <(objdump -T "$tree/lib/chillifries/libwgpu_native.so") | grep -o 'GLIBC_[0-9.]*' | sort -uV | tail -1)

rm -rf "$OUT/chillifries-linux"
mv "$tree" "$OUT/chillifries-linux"
if [ -n "${TAR:-}" ]; then
  tar -C "$OUT" --owner=0 --group=0 --sort=name --transform "s,^chillifries-linux,chillifries-$VERSION," \
    -czf "$OUT/chillifries-$VERSION-linux-x86_64.tar.gz" chillifries-linux
fi
echo "$OUT/chillifries-linux $VERSION, ${glibc/_/ } and newer, $(du -sk "$OUT/chillifries-linux" | cut -f1) KB"
