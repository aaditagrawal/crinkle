# Graphics library (Linux)

`ui` draws through wgpu-native. We ship our own build of v29.0.1.1: same headers, same 228 exported functions, same pixels.
macOS uses Metal directly and needs none of this.

```sh
scripts/build-wgpu.sh OUTDIR     # git, patch and docker; about 90 s on 8 cores
```

`OUTDIR/lib/libwgpu_native.so` is a drop-in for the official library. `OUTDIR/static/libwgpu_native.a` links into the program instead:
put only that folder on the `-L` path and add `-Wl,--gc-sections`. Two builds in different folders give the same bytes. Needs glibc 2.30.

What differs from upstream:

| Change | Why |
|---|---|
| `MemoryHints::MemoryUsage` and `scripts/gpu-allocator.patch` | GPU memory comes in 2 MiB blocks, or as large as one texture needs (at 1 MiB and below Mesa takes it from larger blocks of its own and keeps those). Upstream starts at 128 and 64 MiB; with the hint alone at 8 and 4, and doubles each next one up to 64. Empty blocks go back |
| Vulkan only, WGSL only | the GLES backend loads EGL and another Mesa driver at start |
| `wgpuInstanceCreateSurface` answers NULL on failure | upstream aborts. With GLES gone that would crash every machine without a Vulkan driver; now `ui.run` returns 2 |
| LTO, one unit, `opt-level=s`, `panic=abort`, no unwind tables | size. A panic could never cross the C API anyway |

## Load one Vulkan driver (do this in `main`)

This matters more than the library. The Vulkan loader opens **every** installed driver to list the GPUs, and keeps them open:
all of Mesa, LLVM through lavapipe, and NVIDIA's, even when the window draws on Intel.
Choose one before the first window and before any thread starts, and try again with all if no window opens.

`app/driver.blood` does it on Linux:

1. `keep_memory_small()`: a fixed mmap threshold of 128 KB, a trim threshold of 256 KB and three malloc arenas, so large buffers go
   back to the system when freed. `Tidy` and `give_back` do the rest: after 30 s with work in them a helper calls `malloc_trim`. A
   random tour of 300 s on the real library, a song loaded, ends at 58 MB PSS with it and at 86 without.
2. `choose_driver()` finds the card the machine booted on (`boot_vga`) and sets `VK_ICD_FILENAMES` to its driver's description, and
   `VK_LOADER_LAYERS_DISABLE=~implicit~`: a layer that sorts cards opens all of them. It changes nothing when any of the loader's own
   variables is set or the driver is not one it knows. `VK_ICD_FILENAMES` works in every loader, unlike `VK_LOADER_DRIVERS_SELECT`.
3. `warm_driver(library)` loads the driver's library on a helper while the window's thread still talks to the desktop.
4. No window opened: `allow_all_drivers()` and open it once more. That finds `intel_hasvk` for Intel before 2015.

Tried on the laptop below: by itself it loads only Intel's driver and never opens the NVIDIA card; `VK_ICD_FILENAMES=.../nvidia_icd.x86_64.json`
draws on the NVIDIA; with a broken `intel_icd` file the first try fails and the second draws, on the NVIDIA.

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

### In the player

Memory from the i915 driver in MB (`drm-total-system0`), the mock's library, one run each. "Before" doubled its blocks and kept every cover up to 64 MB:

| | 1920 x 1080 before | now | 960 x 600 before | now |
|---|---|---|---|---|
| start, Home | 80 | 60 | 59 | 41 |
| Albums, scrolled | 112 | 89 | 59 | 47 |
| Songs, scrolled | 112 | 77 | 59 | 49 |
| an album, a playlist | 112 | 73 to 75 | 59 | 47 to 49 |

With the official shared library the same program took about 226. What is left at 1920 x 1080: three swapchain images 24, Mesa's boxes for small
buffers and its pools 22, the text atlas 4, `ui`'s buffers 3, covers and pictures 4 to 25, holes between them 4 to 10.
`ANV_DEBUG=no-slab` takes 14 off Mesa's share, but costs about 1 ms of processor time a frame in the songs table, so it is not set.
An encoder gets 2 command buffers and not 16: the 16 held 2 MB of heap at the start and 5 after a minute of use.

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
| `malloc_trim`, `MALLOC_ARENA_MAX`, a lower mmap threshold | 0.4, 0 and 1 MB in this small window. In the player, where songs come and go, all three are worth it |
| Naga (the shader compiler inside wgpu) at `opt-level=3` | 344 KB more and no faster start: medians 304 and 303 ms, 24 starts each by turns on a busy laptop |
| Implicit Vulkan layers | Turning them off saved nothing |
