# Packaging

What the build scripts copy. The binary is called `crinkle` on both systems: the window id, the desktop file and
the media controls all match on that name.

## `scripts/build-linux.sh`, under the prefix (`/usr`, or `~/.local`)

| From | To |
| --- | --- |
| the built binary | `bin/crinkle` |
| `packaging/linux/crinkle.desktop` | `share/applications/crinkle.desktop` |
| `packaging/linux/com.crinkle.player.metainfo.xml` | `share/metainfo/com.crinkle.player.metainfo.xml` |
| `app/assets/icon/hicolor/` (the whole tree) | `share/icons/hicolor/` |
| `packaging/licenses/`: the licences of Blood, of a Wayland protocol its `ui` contains, and of the Rust crates inside wgpu-native | `share/licenses/crinkle/` |

`Exec=crinkle` needs `bin` on the session's PATH; for any other place write the absolute path into the installed copy.

The Fedora package, `packaging/rpm/crinkle.spec`, takes the same tree; see `docs/FEDORA.md`.

## `scripts/build-macos.sh`, under `Crinkle.app/Contents`

| From | To |
| --- | --- |
| the built binary | `MacOS/crinkle` |
| `packaging/macos/Info.plist.in`, with `@VERSION@`, `@BUILD@` and `@MIN_MACOS@` filled in | `Info.plist` |
| `iconutil -c icns app/assets/icon/Crinkle.iconset -o Crinkle.icns` | `Resources/Crinkle.icns` |

`@MIN_MACOS@` is the binary's own deployment target (Blood's default is 15.0). Check with `plutil -lint`, then sign last.
No plist key forces dark; the window sets it. No other permission text belongs in the plist: the app asks for nothing else.

## Icon

`uv run --script app/assets/icon/draw.py` rewrites every icon file. Edit the script, never the output.

## Still open

The metainfo has no homepage, developer, project licence or release entry, because none has been decided.
`appstreamcli validate --no-net` fails on the missing homepage until then.
