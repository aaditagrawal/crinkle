#!/bin/bash
# Builds Crinkle for Linux on x86-64: scripts/build-linux.sh [OUTDIR]     (default build)
# Writes OUTDIR/crinkle-linux/{bin,share}, which runs from any folder or copied into /usr or ~/.local.
# Needs Blood 0.0.22, git, clang, binutils and the headers named in docs/BUILD.md. No root.
#   ENTRY=app.main        what to build, for example app.demo.main for the window on invented songs
#   VERSION=1.2.3         default: `version` in app/package.blood, else 0.1.0
#   WGPU=DIR              folder with include/webgpu and static/libwgpu_native.a (default: what build-wgpu.sh made)
#   DEV=DIR               prefix with the development headers and libraries (default /usr)
#   CLANG=PATH            default: clang in DEV/bin or on PATH
#   DB=DIR                Blood's store (default .blood-linux)
#   DISTRO=1              a package for the system it is built on: that system's glibc and its LDFLAGS, nothing older
#   BLOOD_OFFLINE=1       takes Blood's packages from BLOOD_PKG_CACHE as they are, without git or a network
#   BLOOD_CPU=generic     for every x86-64 processor instead of Haswell, Zen and newer
#   TAR=1                 also writes OUTDIR/crinkle-VERSION-linux-x86_64.tar.gz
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
[ -n "${BLOOD_OFFLINE:-}" ] || command -v git >/dev/null || die "no git, which Blood fetches its packages with"
if [ -z "${CLANG:-}" ]; then CLANG=$DEV/bin/clang; [ -x "$CLANG" ] || CLANG=$(command -v clang) || die "no clang"; fi
OBJCOPY=$(command -v objcopy) && command -v objdump >/dev/null || die "no objcopy and objdump: install binutils"
for d in "${WGPU:-build/wgpu-lean}" "$home/wgpu-lean"; do
  if [ -f "$d/static/libwgpu_native.a" ] && [ -f "$d/include/webgpu/wgpu.h" ]; then found=$(cd "$d" && pwd); break; fi
  [ -z "${WGPU:-}" ] || die "$WGPU has no static/libwgpu_native.a or include/webgpu/wgpu.h"
done
WGPU=${found:-}
[ -n "$WGPU" ] || die "no wgpu-native: run scripts/build-wgpu.sh first, or set WGPU"
for h in wayland-client.h xkbcommon/xkbcommon.h xcb/randr.h harfbuzz/hb.h fontconfig/fontconfig.h freetype2/ft2build.h alsa/asoundlib.h; do
  [ -f "$DEV/include/$h" ] || die "$DEV/include/$h is missing, see docs/BUILD.md"
done

VERSION=${VERSION:-$(sed -nE 's/^ *version: *"([0-9.]+)".*/\1/p' app/package.blood | head -1)}
VERSION=${VERSION:-0.1.0}
grep -qF "VERSION: str = \"$(sed -nE 's/^ *version: *"([0-9.]+)".*/\1/p' app/package.blood | head -1)\"" app/launch.blood ||
  die "app/launch.blood and app/package.blood name different versions"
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
  printf '#!/bin/bash\nCLANG=%q OBJCOPY=%q WGPU=%q LIBS=%q DEV=%q RUN_WITH=%q DISTRO=%q FLAGS=%q\n' \
    "$CLANG" "$OBJCOPY" "$WGPU" "$libs" "$DEV" "$run_with" "${DISTRO:-}" "${DISTRO:+${LDFLAGS:-}}"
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
  # The graphics library goes into the program: one file to start, and what `ui` never calls is left out.
  # A distribution's own flags come last, because Blood too asks for no build id.
  [ -n "$DISTRO" ] || args+=("$here/old-libm.o")
  exec "$CLANG" -L"$WGPU/static" -L"$LIBS" -Wl,--gc-sections,-O1,--build-id=none,-s "${args[@]}" \
    -lwgpu_native -lwayland-client -lxkbcommon -lxcb -lxcb-randr -lharfbuzz -lfontconfig -lfreetype -lm -ldl -lpthread $FLAGS
fi
# `ui` names its libraries with inline assembly, which Blood refuses in a package from outside. They are named above instead.
inc=$DEV/include; [ "$DEV" = /usr ] || inc=$here/include
"$CLANG" ${DISTRO:+-fPIE} -U__ELF__ -DUI_LINUX_HAS_WGPU=1 -I"$here/include" -I"$inc/freetype2" -I"$inc/harfbuzz" "${args[@]}" || exit
[ -z "$DISTRO" ] || exit 0
# New headers send strtol to a name that only glibc 2.38 has. The old name reads the same numbers.
case " $* " in *" -c "*) if [ -f "$object" ]; then exec "$OBJCOPY" --redefine-sym __isoc23_strtol=strtol "$object"; fi ;; esac
WRAPPER
} > "$cc/bin/cc"
chmod +x "$cc/bin/cc"

# glibc gave these new versions lately, and a program built here would ask for the newest. Every x86-64 glibc has the old
# ones, which compute the same. Each name becomes a jump to its old version.
{
  echo .text
  for f in fmod hypot cosh sinh fmodf atan2f acosf asinf coshf sinhf; do
    printf '.symver old_%s,%s@GLIBC_2.2.5\n.globl %s\n.hidden %s\n.type %s,@function\n%s: jmp old_%s@PLT\n' $f $f $f $f $f $f $f
  done
  echo '.section .note.GNU-stack,"",@progbits'
} > "$cc/old-libm.s"
"$cc/bin/cc" -c "$cc/old-libm.s" -o "$cc/old-libm.o"

# The new tree grows beside the old one and replaces it only when it is whole.
work=$(mktemp -d "$OUT/.linux.XXXXXX")
trap 'rm -rf "$work"' EXIT
tree=$work/crinkle-linux
mkdir -p "$tree/bin" "$tree/share/crinkle" "$tree/share/licenses/crinkle"

[ -n "${BLOOD_OFFLINE:-}" ] || blood pkg fetch >/dev/null # the packages package.lock names, on a fresh checkout
BLOOD_CC=$cc/bin/cc blood --db "$DB" build "${ENTRY:-app.main}" -o "$tree/bin/crinkle"

if [ -d "$WGPU/licenses" ]; then cp -R "$WGPU/licenses" "$tree/share/licenses/crinkle/wgpu-native"; fi
install -Dm644 -t "$tree/share/licenses/crinkle" packaging/licenses/*.txt
install -Dm644 LICENSE "$tree/share/licenses/crinkle/LICENSE"
install -Dm644 -t "$tree/share/applications" packaging/linux/crinkle.desktop
install -Dm644 -t "$tree/share/metainfo" packaging/linux/io.github.aaditagrawal.Crinkle.metainfo.xml
install -Dm644 -t "$tree/share/man/man1" packaging/linux/crinkle.1
if [ -d app/assets/icon/hicolor ]; then mkdir -p "$tree/share/icons"; cp -R app/assets/icon/hicolor "$tree/share/icons/"; fi
if [ -d app/assets/fonts ]; then cp -R app/assets/fonts "$tree/share/crinkle/fonts"; fi
if command -v desktop-file-validate >/dev/null; then desktop-file-validate "$tree/share/applications/crinkle.desktop"; fi

# Nothing in the result may point back at this machine.
dyn=$(objdump -p "$tree/bin/crinkle")
if grep -E 'R(UN)?PATH' <<<"$dyn"; then die "the binary looks for libraries in a folder of its own"; fi
if grep -q 'NEEDED.*wgpu' <<<"$dyn"; then die "the binary asks for a wgpu library"; fi
glibc=$(objdump -T "$tree/bin/crinkle" | grep -o 'GLIBC_[0-9.]*' | sort -uV | tail -1)

if [ -z "${DISTRO:-}" ] && [ "$(printf '%s\n' GLIBC_2.39 "$glibc" | sort -V | tail -1)" != GLIBC_2.39 ]; then
  echo "build-linux: this program needs ${glibc/_/ } and will not start on Ubuntu 24.04; see old-libm.s in scripts/build-linux.sh:" >&2
  objdump -T "$tree/bin/crinkle" | grep -F "($glibc)" >&2
fi

rm -rf "$OUT/crinkle-linux"
mv "$tree" "$OUT/crinkle-linux"
if [ -n "${TAR:-}" ]; then
  tar -C "$OUT" --owner=0 --group=0 --sort=name --transform "s,^crinkle-linux,crinkle-$VERSION," \
    -czf "$OUT/crinkle-$VERSION-linux-x86_64.tar.gz" crinkle-linux
fi
echo "$OUT/crinkle-linux $VERSION, ${glibc/_/ } and newer, $(du -sk "$OUT/crinkle-linux" | cut -f1) KB"
