# Graphics library (Linux)

`ui` draws through wgpu-native. We ship our own build of v29.0.1.1: same headers, same 228 exported functions, same pixels.
macOS uses Metal directly and needs none of this.

```sh
scripts/build-wgpu.sh OUTDIR     # git and docker; about 90 s on 8 cores
```

`OUTDIR/lib/libwgpu_native.so` is a drop-in for the official library. `OUTDIR/static/libwgpu_native.a` links into the program instead:
put only that folder on the `-L` path and add `-Wl,--gc-sections`. Two builds in different folders give the same bytes. Needs glibc 2.30.

What differs from upstream:

| Change | Why |
|---|---|
| `MemoryHints::MemoryUsage` | GPU memory comes in 8 and 4 MiB blocks, not 128 and 64 |
| Vulkan only, WGSL only | the GLES backend loads EGL and another Mesa driver at start |
| `wgpuInstanceCreateSurface` answers NULL on failure | upstream aborts. With GLES gone that would crash every machine without a Vulkan driver; now `ui.run` returns 2 |
| LTO, one unit, `opt-level=s`, `panic=abort`, no unwind tables | size. A panic could never cross the C API anyway |

## Load one Vulkan driver (do this in `main`)

This matters more than the library. The Vulkan loader opens **every** installed driver to list the GPUs, and keeps them open:
all of Mesa, LLVM through lavapipe, and NVIDIA's, even when the window draws on Intel.
Choose one before the first window and before any thread starts, and try again with all if no window opens.

```blood
pub shareable extern service EnvSys {
    fn setenv(name: std.ffi.CStr, value: std.ffi.CStr, overwrite: i32) -> i32 = "setenv"
    fn unsetenv(name: std.ffi.CStr) -> i32 = "unsetenv"
}

/// The loader's pattern for what a graphics card's `uevent` file says. `.None` when it should look at every driver.
pub fn pattern(uevent: str) -> Option<std.ffi.CStr> {
    for l in uevent.lines() {
        match l {
            "DRIVER=i915" | "DRIVER=xe" => return .Some(c"intel_icd*")
            "DRIVER=amdgpu" => return .Some(c"radeon_icd*,amd_icd*")
            "DRIVER=nvidia" => return .Some(c"nvidia_icd*")
            "DRIVER=nouveau" => return .Some(c"nouveau_icd*")
            _ => {}
        }
    }
    .None
}

/// Picks the driver of the GPU the machine booted on. Answers false, changing nothing, when the user chose
/// already or its driver is not one we know.
pub fn choose() -> bool needs { std.sys.Env, std.sys.Fs, EnvSys } {
    for name in ["VK_LOADER_DRIVERS_SELECT", "VK_LOADER_DRIVERS_DISABLE", "VK_DRIVER_FILES", "VK_ICD_FILENAMES"] {
        if std.sys.Env.var(name).is_some() { return false }
    }
    for i in 0..8u64 {
        let dir = "/sys/class/drm/card${i}/device"
        if line("$dir/boot_vga").trim() != "1" { continue }
        let .Some(p) = pattern(line("$dir/uevent")) else { return false }
        return EnvSys.setenv(c"VK_LOADER_DRIVERS_SELECT", p, 1) == 0
    }
    false
}

priv fn line(path: str) -> str needs { std.sys.Fs } {
    std.sys.Fs.read_text(path) catch { std.sys.IoError { .. } => "", std.Malformed { .. } => "" }
}
```

In `main`: `let chosen = choose()`, open the window, and if that gives 2 and `chosen` is true, `EnvSys.unsetenv(c"VK_LOADER_DRIVERS_SELECT")`
and open it once more. The package needs `ffi: Ffi { symbols: ["setenv", "unsetenv"] }` and `caps: [.Env, .Fs]`.
Loaders before 1.3.234 (Ubuntu 22.04) ignore the variable: nothing breaks, nothing is saved.
Intel before 2015 needs `intel_hasvk`: the first try fails there and the second finds it.

## Numbers

`ui.smoke.main`, a 640 x 400 window at rest. PSS of the process in MB.

Laptop, Intel UHD (Comet Lake) with an NVIDIA GTX 1650 Ti beside it, Fedora 45, Mesa 26.3.2. One run each, `bench/measure.py rest --settle 8 --secs 10`:

| | PSS | private dirty | GPU memory (i915) |
|---|---|---|---|
| official library, all drivers | 104.5 | 34.4 | 211 |
| lean library, `intel_icd*` only | **21.4** | 17.5 | 35 |

| Where it went | official | lean + one driver |
|---|---|---|
| NVIDIA's libraries | 54.7 | 0 |
| malloc heap | 18.0 | 12.5 |
| LLVM and lavapipe | 11.6 | 0 |
| wgpu-native | 5.8 | 2.7 |
| Intel driver | 4.5 | 2.5 (another process shared it; 4.5 alone) |
| anonymous | 3.0 | 0.3 |
| EGL, GL, drm | 2.3 | 0 |
| program, fonts, text and other libraries | 4.6 | 3.4 |

The lean run used the build from just before the NULL answer was added; nothing else differs. Both changes were made in the one run, so their shares are read from the table, not measured apart.
Both runs were made with the laptop busy (load 14 to 16), which moves times but not memory.

Cloud VM, Ubuntu 24.04, no GPU, so lavapipe draws on the CPU: more than half of the lean figure is LLVM and the software driver, which Intel and NVIDIA don't need.
Medians of 3; start is 20 interleaved runs of `--frames 1`, process start to exit after one frame.

| | window | headless | start |
|---|---|---|---|
| official | 120.5 | 124.7 | 165 ms |
| official, one driver | 107.4 | 111.9 | 155 ms |
| lean | 95.3 | 103.1 | 143 ms |
| lean, one driver | 81.9 | 90.4 | 139 ms |
| lean, one driver, linked statically | 81.6 | | 113 ms, against 116 for the shared one in the same round |

Files: official 9.3 MB, lean 3.1 MB. Program and library: 4.55 MB shared, 4.28 MB static.

AMD is not measured. Fedora's Radeon driver links LLVM, so expect about 9 MB more there than on Intel.

## What else is in there

| Part | Can we change it? |
|---|---|
| `ui`'s text atlas: 2048 x 2048 bytes in the heap, all written at start and again when a face is registered | No. 4 MB in every app; it takes a change in `ui` |
| `ui`'s instance arrays | No, but only pages that were drawn into count |
| Images | `ui` uploads RGBA8 only, so a grayscale cover costs 4 bytes a pixel; there is no R8 path. At most **256 images** at once: upload answers `none` after that. Upload at the size drawn and `release_image` what scrolled away |
| Uploads and swapchain | They live in GPU memory. The i915 mappings add nothing to PSS, but on an integrated GPU they still use system RAM |
| Swapchain images | No. `ui` asks for 3 and Mesa's minimum on X11 is 3 (read on lavapipe; Wayland not checked) |
| Shader cache | Leave it on. The first start without a cache showed 96 MB instead of 82 on lavapipe |
| Fontconfig | A private config with one folder saved under 0.5 MB, and loses the system's faces. Not worth it |
| `malloc_trim`, `MALLOC_ARENA_MAX`, a lower mmap threshold | 0.4, 0 and 1 MB. Not worth it |
| Implicit Vulkan layers | Turning them off saved nothing |
