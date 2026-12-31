# Building Crinkle

Both scripts take one argument, the folder for the result (default `build`), and settings from the environment.
A finished result replaces the last one; a failed build leaves it alone.

| Setting | Meaning | Default |
| --- | --- | --- |
| `ENTRY` | what to build | `app.main`; `app.demo.main` is the window on invented songs, with no server |
| `VERSION` | the version in file names and the bundle | `version` in `app/package.blood`, else `0.1.0` |
| `DB` | Blood's store; delete it to build from nothing | `.blood-macos`, `.blood-linux` |

Both need Blood 0.0.22 on `PATH` or in `~/.blood/bin`, and `git`, which Blood fetches its packages with.

## macOS

```
scripts/build-macos.sh            # build/Crinkle.app
ZIP=1 scripts/build-macos.sh      # and build/Crinkle-VERSION-macos-arm64.zip
```

Runs on a Mac with Apple silicon and the Command Line Tools (`xcode-select --install`). Xcode is not needed. The
result runs on macOS 15 and newer. The 0.4.0 bundle defaults to build 306. Other versions use the number of
commits. Set `BUILD` to override either default.

The signature is ad hoc. The app opens on the Mac that built it. On another Mac a downloaded copy is stopped by
Gatekeeper until it is allowed under System Settings, Privacy & Security. Only a Developer ID signature and
notarisation remove that step, and they need a paid Apple account.

The bundle is about 8.7 MB and its zip 4.4 MB. Closing its window hides it, as Cmd+H does, and Cmd+Q quits. `pmset -g assertions`
lists "Playing music" while it plays.

### Checking a Mac build

`--headless-render` skips the native menu bar. The desktop tests exercise AppKit with a real menu, including
separators. To check the complete launch as well, run the bundle in a Mac desktop session with an empty profile.

```sh
blood --db .blood-macos test app desk
(
    profile=$(mktemp -d) || exit 1
    trap 'rm -rf -- "$profile"' EXIT
    HOME="$profile" CRINKLE_OUTPUT=null build/Crinkle.app/Contents/MacOS/crinkle
)
```

Type in the server field and use Tab to reach the other fields. Cmd+W should hide the window. Reopen it from
the Dock and press Cmd+Q with the caret in a field. The command should return with exit status 0.

## Linux

```
scripts/build-wgpu.sh             # once: build/wgpu-lean, the graphics library
scripts/build-linux.sh            # build/crinkle-linux
TAR=1 scripts/build-linux.sh      # and build/crinkle-VERSION-linux-x86_64.tar.gz
```

The build needs clang 19 or newer (`ui` uses `#embed`), binutils and these development packages:

```
Fedora   clang binutils wayland-devel libxkbcommon-devel libxcb-devel harfbuzz-devel fontconfig-devel freetype-devel alsa-lib-devel
Debian   clang binutils libwayland-dev libxkbcommon-dev libxcb1-dev libxcb-randr0-dev libharfbuzz-dev libfontconfig-dev libfreetype-dev libasound2-dev
```

Without root, unpack the same packages into a folder and pass its `usr` as `DEV`. The script finds
`~/.local/share/chillifries-toolchain/root/usr` by itself. `CLANG` names another compiler, and `WGPU` another folder
with `include/webgpu` and `static/libwgpu_native.a`.

The result, one stripped program with the graphics library inside:

```
bin/crinkle
share/crinkle/fonts/               found from where the program lies, so the folder can be anywhere
share/applications, share/metainfo, share/icons, share/licenses
```

Copy `bin` and `share` into `~/.local` or `/usr` to install it. The menu entry starts `crinkle` by name, so
`bin` has to be on the session's `PATH`.

The other machine needs glibc 2.34, a Haswell or Zen processor (Blood compiles for x86-64-v3), a Vulkan driver, and
the libraries every desktop has: wayland-client, xkbcommon, xcb, xcb-randr, harfbuzz, fontconfig, freetype, asound.

`BLOOD_CPU=generic` builds for older processors too. The [Fedora package](FEDORA.md) does that, and sets `DISTRO=1` to use what its
Fedora has.

### Why the script brings its own compiler wrapper

Blood reads C headers only from the system or from the compiler's own prefix, and refuses inline assembly in packages
from outside the project. `ui` uses inline assembly to name the libraries it links. So the script writes a small `cc`
into the store that turns that part off, names the libraries itself, and keeps every path of this machine out of the program.

`app.main` built from this script was started on clean Ubuntu 24.04 and Fedora 45 images, from another folder and with no toolchain:
it draws the sign-in page in its own faces.

## Looking at the window without a screen

Every program with a window can draw into a file, on both systems and over ssh:

```
HOME=$(mktemp -d) CRINKLE_OUTPUT=null build/crinkle-linux/bin/crinkle --headless-render out.png --frames 20
HOME=$(mktemp -d) CRINKLE_OUTPUT=null build/Crinkle.app/Contents/MacOS/crinkle --headless-render out.png --frames 20
```

The picture is 2560 by 1600. The empty `HOME` keeps it away from your own account and queue. On Linux also unset
`XDG_CONFIG_HOME`, `XDG_STATE_HOME`, `XDG_CACHE_HOME` and `XDG_RUNTIME_DIR` when they are set. Linux draws with any
Vulkan driver, Mesa's lavapipe included.
