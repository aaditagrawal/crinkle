# Packaging

What the build scripts copy. The binary is called `chillifries` on both systems: the window id, the desktop file and
the media controls all match on that name.

## `scripts/build-linux.sh`, under the prefix (`/usr`, or `~/.local`)

| From | To |
| --- | --- |
| the built binary | `bin/chillifries` |
| `packaging/linux/chillifries.desktop` | `share/applications/chillifries.desktop` |
| `packaging/linux/com.chillifries.player.metainfo.xml` | `share/metainfo/com.chillifries.player.metainfo.xml` |
| `app/assets/icon/hicolor/` (the whole tree) | `share/icons/hicolor/` |
| `packaging/licenses/`: Blood's licence and those of the Rust crates inside wgpu-native | `share/licenses/chillifries/` |

`Exec=chillifries` needs `bin` on the session's PATH; for any other place write the absolute path into the installed copy.

## `scripts/build-macos.sh`, under `Chillifries.app/Contents`

| From | To |
| --- | --- |
| the built binary | `MacOS/chillifries` |
| `packaging/macos/Info.plist.in`, with `@VERSION@`, `@BUILD@` and `@MIN_MACOS@` filled in | `Info.plist` |
| `iconutil -c icns app/assets/icon/Chillifries.iconset -o Chillifries.icns` | `Resources/Chillifries.icns` |

`@MIN_MACOS@` is the binary's own deployment target (Blood's default is 15.0). Check with `plutil -lint`, then sign last.
No plist key forces dark; the window sets it. No other permission text belongs in the plist: the app asks for nothing else.

## Icon

`uv run --script app/assets/icon/draw.py` rewrites every icon file. Edit the script, never the output.

## Still open

The metainfo has no homepage, developer, project licence or release entry, because none has been decided.
`appstreamcli validate --no-net` fails on the missing homepage until then.
