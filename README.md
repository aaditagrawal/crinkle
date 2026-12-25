# Crinkle

A music player for [Navidrome](https://www.navidrome.org), for Linux and macOS, written in [Blood](https://blood-lang.org).

![Home, an album, now playing and a visualiser, with invented music](docs/pictures/crinkle.png)

## Install

On Fedora 43, 44 and 45:

```
sudo dnf copr enable aaditagrawal/apps
sudo dnf install crinkle
```

Elsewhere, build it.

## Build

```
scripts/build-wgpu.sh      # Linux, once: the graphics library (needs Docker)
scripts/build-linux.sh     # build/crinkle-linux/bin/crinkle
scripts/build-macos.sh     # build/Crinkle.app
```

What each system needs is in [docs/BUILD.md](docs/BUILD.md). To install on Linux, copy `bin` and `share` into `~/.local`.

## From outside

Media keys and the desktop's media panel work by themselves. For keys of your own, `crinkle --play-pause`, `--next` and `--previous` reach the
Crinkle that runs. What else it keeps to is in [docs/STANDARDS.md](docs/STANDARDS.md).

## Keys

| | |
|---|---|
| Space | play, pause |
| Ctrl+Left, Ctrl+Right | previous, next |
| Ctrl+Up, Ctrl+Down, M | louder, softer, mute |
| Left, Right | seek, in now playing |
| 1 2 3 4 | Home, Albums, Artists, Songs |
| Esc | back |
| `/` | search |
| Enter | play the row |
| N, Shift+N | play next, play last |
| Alt+Up, Alt+Down | move in Up next or in your playlist |
| Delete | remove from Up next or from your playlist |
| F2 | rename your playlist |
| Ctrl+Z | take the last queue edit back, or bring a deleted playlist back |
| F | star, or toggle fullscreen in the selected visualiser |
| O | repeat this song |
| Shift+1 to Shift+5, Shift+0 | rate the song, take the rating away |
| Z | sleep timer: 15, 30, 45, 60 minutes, end of the song, off |
| Ctrl+click, Shift+click, Shift+Up, Shift+Down | choose several songs |
| Ctrl+A, Esc | choose all, none |
| R | radio from this song |
| S | shuffle |
| L | show Lyrics, or fold them when already open in the sidebar |
| Ctrl+, or T | Settings (also the gear beside Search or the Crinkle logo below playlists) |
| V | the next visualiser |
| A | open the album |
| Ctrl `+` `-` `0` | size of everything |
| Ctrl+Q | quit, from anywhere |

On a Mac, Cmd takes the place of Ctrl. Drag songs onto Up next or onto a playlist, or to another place in your own; click a column to sort.

Choose **Lyrics** or **Visualiser** below Up next or beside the cover in Now Playing.
The four corners beside Visualiser open it fullscreen. Use **Esc** to return to the same page.

## Lyrics

Crinkle asks Navidrome first. If the playing song has no lyrics there, Crinkle searches LRCLIB and NetEase
by title and lead artist. Album and track length help choose a match on your device. The Lyrics tab names
the online source. Click a timed line to seek.

Open **Settings → Online lyrics** to choose sources. SimpMusic and Genius are optional. Turn all four off
for **Server only**. Restoring a paused queue won't search online until you play the song or click **Find online**.

## Read on

- [docs/DESIGN.md](docs/DESIGN.md): what it should be, and what was decided
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md): the packages, and what each may know
- [docs/FEDORA.md](docs/FEDORA.md): the Fedora package, and how a version is released
- [docs/PERFORMANCE.md](docs/PERFORMANCE.md): measured beside Feishin, misses included
- [How Crinkle finds lyrics and which Feishin features could come next](docs/FEISHIN.md)
- [docs/ACCEPTANCE.md](docs/ACCEPTANCE.md): the checks, and where they stand
- [bench/README.md](bench/README.md): how to measure again

## Good to know

Blood is young, and the encryption behind `https` is its own, not independently audited. Drawing goes through Blood's `ui`
package, which holds some C, and on Linux through wgpu-native, which is Rust. Everything in this repository that ends up in the program is Blood.

## Licence

[MIT](LICENSE). What Crinkle ships from others keeps its own: [packaging/licenses](packaging/licenses) and the `OFL.txt` files beside the fonts.
