#!/bin/bash
# Builds the wgpu-native that Chillifries ships on Linux: the official C API, with less memory.
#   scripts/build-wgpu.sh [OUTDIR]     (default build/wgpu-lean) gets include/ lib/ static/ licenses/ BUILD.txt
# Needs git, patch and docker. It compiles in a pinned Debian 11 image, so the result runs on glibc 2.31 and newer.
#   VARIANT=stock   upstream's source and features with our compiler flags, to compare against
#   OPT=s|2|3       optimisation level (default s: 1 MB smaller than 3, and just as fast for a user interface)
#   WORK=DIR        sources and caches (default OUTDIR.work); it can be deleted afterwards
set -euo pipefail

TAG=v29.0.1.1
COMMIT=6aed50955d934ac36049ba8d002034841633ae02
IMAGE=docker.io/library/rust@sha256:fae8ebcb8eda28d37df2b965c87c15a572dac2b6d3893a72d6dea99d700d1786 # 1.93.1 on Debian 11
DEBIAN=20260223T000000Z
OUT=$(realpath -m "${1:-build/wgpu-lean}")
WORK=$(realpath -m "${WORK:-$OUT.work}")
VARIANT=${VARIANT:-lean}
OPT=${OPT:-s}
SRC=$WORK/src-$VARIANT

mkdir -p "$OUT" "$WORK/cargo" "$WORK/target"
[ -d "$SRC/.git" ] || git clone -q -c advice.detachedHead=false --depth 1 -b "$TAG" https://github.com/gfx-rs/wgpu-native "$SRC"
git -C "$SRC" checkout -q --force "$COMMIT"
git -C "$SRC" submodule update -q --init --depth 1 ffi/webgpu-headers

flags="-C link-arg=-Wl,-soname,libwgpu_native.so -C link-arg=-Wl,-z,separate-code --remap-path-prefix=/work/cargo=/cargo --remap-path-prefix=/work/src-$VARIANT=/wgpu-native"
[ "$(uname -m)" != x86_64 ] || flags+=" -C target-cpu=x86-64-v3" # what Blood itself asks for
features=()
panic=unwind
target=$VARIANT-$OPT
if [ "$VARIANT" = lean ]; then
  # Take GPU memory in small blocks instead of 128 and 64 MiB, the C API has no switch for it, and see the patch below.
  sed -i 's/memory_hints: Default::default(),/memory_hints: wgt::MemoryHints::MemoryUsage,/' "$SRC/src/conv.rs"
  [ "$(grep -c 'memory_hints: wgt::MemoryHints::MemoryUsage,' "$SRC/src/conv.rs")" = 1 ]
  # With no working driver, answer NULL as `ui` expects, so the app can say so. Upstream aborts the process.
  sed -i 's/Err(cause) => handle_error_fatal(cause, "wgpuInstanceCreateSurface"),/Err(cause) => { eprintln!("wgpu: {}", format_error(\&cause)); return std::ptr::null() }/' "$SRC/src/lib.rs"
  [ "$(grep -c 'return std::ptr::null() }$' "$SRC/src/lib.rs")" = 3 ]
  # Vulkan only: the GLES backend loads EGL and a second Mesa driver at start, even when Vulkan is asked for.
  features=(--no-default-features --features wgsl,vulkan)
  # The C API never catches a panic: `extern "C"` aborts on one either way.
  panic=abort
  # Blocks of 2 MiB that stay so, where the allocator doubles each next one, and none kept that nobody uses.
  patch=$(realpath "$(dirname "$0")/gpu-allocator.patch")
  target+=-$(cat "$patch" "$0" | sha256sum | cut -c1-8) # Cargo takes a dependency for unchanged, whatever is in its files
  flags+=" -C force-unwind-tables=no"
fi

docker build -q -t chillifries-wgpu-build - >/dev/null <<DOCKER
FROM $IMAGE
RUN printf 'deb http://snapshot.debian.org/archive/%s/$DEBIAN %s main\n' debian bullseye debian-security bullseye-security > /etc/apt/sources.list \
 && apt-get -o Acquire::Check-Valid-Until=false update -qq && apt-get install -qq -y --no-install-recommends libclang-11-dev
DOCKER

in_box() { docker run --rm --init -u "$(id -u):$(id -g)" -v "$WORK:/work" -w "/work/src-$VARIANT" \
  -e HOME=/tmp -e CARGO_HOME=/work/cargo -e CARGO_TARGET_DIR="/work/target/$target" -e RUSTUP_TOOLCHAIN=1.93.1-x86_64-unknown-linux-gnu \
  -e SOURCE_DATE_EPOCH=0 -e RUSTFLAGS="$flags" -e CARGO_PROFILE_RELEASE_PANIC=$panic \
  -e CARGO_PROFILE_RELEASE_LTO=fat -e CARGO_PROFILE_RELEASE_CODEGEN_UNITS=1 \
  -e CARGO_PROFILE_RELEASE_OPT_LEVEL="$OPT" -e CARGO_PROFILE_RELEASE_STRIP=symbols \
  chillifries-wgpu-build cargo "$@"; }

rm -rf "$WORK"/cargo/registry/src/*/{gpu-allocator-0.28.0,wgpu-hal-29.0.3} # unpacked anew, as they were
in_box fetch --locked
if [ -n "${patch:-}" ]; then
  patch -p1 -d "$WORK"/cargo/registry/src/*/gpu-allocator-0.28.0 < "$patch"
  # Every encoder keeps the command buffers it once had, sixteen at a time and 20 KB each. `ui` uses one or two.
  for f in "$WORK"/cargo/registry/src/*/wgpu-hal-29.0.3/src/vulkan/command.rs; do
    sed -i 's/^const ALLOCATION_GRANULARITY: u32 = 16;/const ALLOCATION_GRANULARITY: u32 = 2;/' "$f"
    [ "$(grep -c '^const ALLOCATION_GRANULARITY: u32 = 2;' "$f")" = 1 ]
  done
fi
in_box build --locked --release "${features[@]}"

built=$WORK/target/$target/release
rm -rf "$OUT"/{include,lib,static,licenses}
install -Dm755 "$built/libwgpu_native.so" "$OUT/lib/libwgpu_native.so"
install -Dm644 "$built/libwgpu_native.a" "$OUT/static/libwgpu_native.a"
install -Dm644 -t "$OUT/include/webgpu" "$SRC/ffi/webgpu-headers/webgpu.h" "$SRC/ffi/wgpu.h"
install -Dm644 -t "$OUT/licenses" "$SRC/LICENSE.MIT" "$SRC/LICENSE.APACHE"
need=$(objdump -T "$OUT/lib/libwgpu_native.so" | grep -o 'GLIBC_[0-9.]*' | sort -uV | tail -1)
{
  echo "wgpu-native $TAG $COMMIT, variant $VARIANT, opt-level $OPT, needs $need"
  (cd "$OUT" && sha256sum lib/libwgpu_native.so static/libwgpu_native.a include/webgpu/*.h)
} | tee "$OUT/BUILD.txt"
