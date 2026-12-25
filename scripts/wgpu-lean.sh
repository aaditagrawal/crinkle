# What makes wgpu-native Crinkle's own. scripts/build-wgpu.sh and packaging/rpm/crinkle.spec source this file.
WGPU_TAG=v29.0.1.1
WGPU_COMMIT=6aed50955d934ac36049ba8d002034841633ae02
# Vulkan only: the GLES backend loads EGL and a second Mesa driver at start, even when Vulkan is asked for.
WGPU_FEATURES=(--no-default-features --features wgsl,vulkan)
WGPU_RUSTFLAGS="-C force-unwind-tables=no"
# Small instead of fast (1 MB, and no slower for a user interface). The C API never catches a panic: `extern "C"` aborts
# on one either way.
WGPU_PROFILE=(SOURCE_DATE_EPOCH=0 CARGO_PROFILE_RELEASE_PANIC=abort CARGO_PROFILE_RELEASE_LTO=fat
  CARGO_PROFILE_RELEASE_CODEGEN_UNITS=1 CARGO_PROFILE_RELEASE_OPT_LEVEL=s CARGO_PROFILE_RELEASE_STRIP=symbols)
WGPU_PATCH=$(realpath "$(dirname "${BASH_SOURCE[0]}")/gpu-allocator.patch")

# wgpu_lean_source SRC: changes wgpu-native itself.
wgpu_lean_source() {
  # Take GPU memory in small blocks instead of 128 and 64 MiB, the C API has no switch for it, and see the patch below.
  sed -i 's/memory_hints: Default::default(),/memory_hints: wgt::MemoryHints::MemoryUsage,/' "$1/src/conv.rs"
  [ "$(grep -c 'memory_hints: wgt::MemoryHints::MemoryUsage,' "$1/src/conv.rs")" = 1 ]
  # With no working driver, answer NULL as `ui` expects, so the app can say so. Upstream aborts the process.
  sed -i 's/Err(cause) => handle_error_fatal(cause, "wgpuInstanceCreateSurface"),/Err(cause) => { eprintln!("wgpu: {}", format_error(\&cause)); return std::ptr::null() }/' "$1/src/lib.rs"
  [ "$(grep -c 'return std::ptr::null() }$' "$1/src/lib.rs")" = 3 ]
}

# wgpu_lean_crates DIR: changes the crates that lie in DIR as name-version.
wgpu_lean_crates() {
  # Blocks of 2 MiB that stay so, where the allocator doubles each next one, and none kept that nobody uses.
  patch -p1 -d "$1/gpu-allocator-0.28.0" < "$WGPU_PATCH"
  # Every encoder keeps the command buffers it once had, sixteen at a time and 20 KB each. `ui` uses one or two.
  sed -i 's/^const ALLOCATION_GRANULARITY: u32 = 16;/const ALLOCATION_GRANULARITY: u32 = 2;/' "$1/wgpu-hal-29.0.3/src/vulkan/command.rs"
  [ "$(grep -c '^const ALLOCATION_GRANULARITY: u32 = 2;' "$1/wgpu-hal-29.0.3/src/vulkan/command.rs")" = 1 ]
}

# wgpu_install SRC BUILT OUT: what scripts/build-linux.sh wants to find in WGPU.
wgpu_install() {
  rm -rf "$3"/{include,static,licenses}
  install -Dm644 "$2/libwgpu_native.a" "$3/static/libwgpu_native.a"
  install -Dm644 -t "$3/include/webgpu" "$1/ffi/webgpu-headers/webgpu.h" "$1/ffi/wgpu.h"
  install -Dm644 -t "$3/licenses" "$1/LICENSE.MIT" "$1/LICENSE.APACHE"
}
