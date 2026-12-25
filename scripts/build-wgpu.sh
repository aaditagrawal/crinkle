#!/bin/bash
# Builds the wgpu-native that Crinkle ships on Linux: the official C API, with less memory.
#   scripts/build-wgpu.sh [OUTDIR]     (default build/wgpu-lean) gets include/ lib/ static/ licenses/ BUILD.txt
# Needs git, patch and docker. It compiles in a pinned Debian 11 image, so the result runs on glibc 2.31 and newer.
# What differs from upstream is in scripts/wgpu-lean.sh, which the Fedora package shares.
#   VARIANT=stock   upstream's source and features with our compiler flags, to compare against
#   OPT=s|2|3       optimisation level (default s: 1 MB smaller than 3, and just as fast for a user interface)
#   WORK=DIR        sources and caches (default OUTDIR.work); it can be deleted afterwards
set -euo pipefail

IMAGE=docker.io/library/rust@sha256:fae8ebcb8eda28d37df2b965c87c15a572dac2b6d3893a72d6dea99d700d1786 # 1.93.1 on Debian 11
DEBIAN=20260223T000000Z
OUT=$(realpath -m "${1:-build/wgpu-lean}")
WORK=$(realpath -m "${WORK:-$OUT.work}")
VARIANT=${VARIANT:-lean}
OPT=${OPT:-s}
SRC=$WORK/src-$VARIANT
lean=$(realpath "$(dirname "$0")/wgpu-lean.sh")
. "$lean"

mkdir -p "$OUT" "$WORK/cargo" "$WORK/target"
[ -d "$SRC/.git" ] || git clone -q -c advice.detachedHead=false --depth 1 -b "$WGPU_TAG" https://github.com/gfx-rs/wgpu-native "$SRC"
git -C "$SRC" checkout -q --force "$WGPU_COMMIT"
git -C "$SRC" submodule update -q --init --depth 1 ffi/webgpu-headers

flags="-C link-arg=-Wl,-soname,libwgpu_native.so -C link-arg=-Wl,-z,separate-code --remap-path-prefix=/work/cargo=/cargo --remap-path-prefix=/work/src-$VARIANT=/wgpu-native"
[ "$(uname -m)" != x86_64 ] || flags+=" -C target-cpu=x86-64-v3" # what Blood itself asks for
features=()
profile=("${WGPU_PROFILE[@]}" CARGO_PROFILE_RELEASE_OPT_LEVEL="$OPT")
target=$VARIANT-$OPT
if [ "$VARIANT" = lean ]; then
  wgpu_lean_source "$SRC"
  features=("${WGPU_FEATURES[@]}")
  target+=-$(cat "$WGPU_PATCH" "$lean" "$0" | sha256sum | cut -c1-8) # Cargo takes a dependency for unchanged, whatever is in its files
  flags+=" $WGPU_RUSTFLAGS"
else
  profile+=(CARGO_PROFILE_RELEASE_PANIC=unwind)
fi

docker build -q -t crinkle-wgpu-build - >/dev/null <<DOCKER
FROM $IMAGE
RUN printf 'deb http://snapshot.debian.org/archive/%s/$DEBIAN %s main\n' debian bullseye debian-security bullseye-security > /etc/apt/sources.list \
 && apt-get -o Acquire::Check-Valid-Until=false update -qq && apt-get install -qq -y --no-install-recommends libclang-11-dev
DOCKER

in_box() { docker run --rm --init -u "$(id -u):$(id -g)" -v "$WORK:/work" -w "/work/src-$VARIANT" \
  -e HOME=/tmp -e CARGO_HOME=/work/cargo -e CARGO_TARGET_DIR="/work/target/$target" -e RUSTUP_TOOLCHAIN=1.93.1-x86_64-unknown-linux-gnu \
  -e RUSTFLAGS="$flags" "${profile[@]/#/--env=}" crinkle-wgpu-build cargo "$@"; }

rm -rf "$WORK"/cargo/registry/src/*/{gpu-allocator-0.28.0,wgpu-hal-29.0.3} # unpacked anew, as they were
in_box fetch --locked
if [ "$VARIANT" = lean ]; then wgpu_lean_crates "$WORK"/cargo/registry/src/*/; fi
in_box build --locked --release "${features[@]}"

built=$WORK/target/$target/release
wgpu_install "$SRC" "$built" "$OUT"
rm -rf "$OUT/lib"
install -Dm755 "$built/libwgpu_native.so" "$OUT/lib/libwgpu_native.so"
need=$(objdump -T "$OUT/lib/libwgpu_native.so" | grep -o 'GLIBC_[0-9.]*' | sort -uV | tail -1)
{
  echo "wgpu-native $WGPU_TAG $WGPU_COMMIT, variant $VARIANT, opt-level $OPT, needs $need"
  (cd "$OUT" && sha256sum lib/libwgpu_native.so static/libwgpu_native.a include/webgpu/*.h)
} | tee "$OUT/BUILD.txt"
