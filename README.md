# Crinkle

A music player for [Navidrome](https://www.navidrome.org), for Linux and macOS, written in [Blood](https://blood-lang.org).

![Home, an album, now playing and a visualiser, with invented music](docs/pictures/crinkle.png)

## Install

On Fedora 43, 44 and 45:

```
sudo dnf copr enable aaditagrawal/apps
sudo dnf install crinkle
```

[Download the latest release](https://github.com/aaditagrawal/crinkle/releases/latest) for Linux x86-64 or Apple silicon.
The Mac app is ad hoc signed and has no Apple notarisation. For Linux, unpack the archive and run `bin/crinkle` inside the extracted directory.

## Spatial stereo

Open **Settings → Spatial stereo** to widen the stereo image. **Off** is the default and leaves the sound
unchanged. Choose **Speakers** or **Headphones** for the output you use, or **Auto** to follow the output
type when macOS identifies it. When the type is unknown, including on Linux through ALSA, **Auto** uses a
gentle setting.

The choice stays on this player. It works on streams and offline albums, leaves the centre and deep bass
in place and skips known mono and multichannel recordings. Each player keeps its own choice when you move
music between devices or listen in a group.

## Devices

Open **Devices** beside volume and choose **Enable devices** on each player using the same Navidrome account. On a server with the optional Devices service, playing a track shares your queue. Use **Share queue** to share a paused queue. The player bar controls the current output even when the sound comes from another device.

Select a row marked **Move here** to transfer playback. The source keeps playing until the destination confirms that it has started. **Add** plays the same queue on another output. **Remove** stops that output while the rest of the group continues. With three or more outputs, **Play only here** keeps just the selected one.

You can pause, change the group, then press Play once. Updated players prepare the same point in the song and use a shared start time. Each player streams directly from Navidrome. Bluetooth, network buffering and speaker latency can still cause audible differences.

Crinkle can receive queues from its own library at normal speed. Keep the receiving app open. **Disable devices** ends participation on this computer. This feature is off by default and requires a compatible service at `/__connect/v1/capabilities` on the same HTTPS server. Ordinary Navidrome servers need no changes for local playback.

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
| P | add the selected songs to playlists |
| Q | open the full queue |
| N, Shift+N | play next, play last. In Queue, move the selected entries |
| Alt+Up, Alt+Down | move in Up next or in your playlist |
| Delete | remove from Up next or from your playlist |
| F2 | rename your playlist |
| Ctrl+Z | take the last queue edit back, or bring a deleted playlist back |
| F | star, or toggle fullscreen in the selected visualiser |
| Shift+F | star or unstar the open album or artist |
| O, Shift+O | repeat this song, repeat the queue |
| Shift+1 to Shift+5, Shift+0 | rate the song, take the rating away |
| Z | sleep timer: 15, 30, 45, 60 minutes, end of the song, off |
| Ctrl+click, Shift+click, Shift+Up, Shift+Down | choose several songs |
| Ctrl+A, Esc | choose all, none |
| R | radio from this song |
| Shift+R | preview radio on an album, artist or playlist page |
| J | jump to the playing song |
| S | shuffle the page, or the upcoming entries in Queue |
| Shift+S | filter Songs |
| L | show Lyrics, or fold them when already open in the sidebar |
| Shift+L | choose lyrics or adjust timing |
| ? | keyboard shortcuts |
| Ctrl+, or T | Settings (also the gear beside Search or the Crinkle logo below playlists) |
| V | the next visualiser |
| A | open the album |
| Ctrl `+` `-` `0` | size of everything |
| Ctrl+Q | quit, from anywhere |

On a Mac, Cmd takes the place of Ctrl. Drag songs onto Up next or onto a playlist, or to another place in your own; click a column to sort.

Choose **Lyrics** or **Visualiser** below Up next or beside the cover in Now Playing.
The four corners beside Visualiser open it fullscreen. Use **Esc** to return to the same page.

## Your library

- Open **Home → Starred** to browse songs, albums and artists separately. The number on Home counts songs. Use the star on an album or artist page to sync that favourite with Navidrome.
- On **Songs**, open **Filters**. Combine genre, artist, year, plays, minimum rating and last played. The filters run locally and last for this session. Play and shuffle use the results. **Clear filters** brings back the full list.
- Select rows with Ctrl-click or Shift-click. Press **P** or click the plus on a song to search writable playlists. Select several, or type a name and choose **Create** to include a new one. **Skip duplicates** checks each destination separately. Confirm with the Add button or Ctrl+Enter.
- Open **Queue** with **Q** or click **Up next**. The search field now looks through the entire queue, including songs already played. Selecting a result jumps to that occurrence. Drag a selection, move it with Alt+Up or Alt+Down, or choose **Play next**, **Last** or **Remove**. The playing entry stays put. Ctrl+Z undoes the whole edit.
- **Repeat all** loops the queue and suspends automatic additions. It removes unplayed automatic suggestions and keeps tracks you chose. The setting survives a restart. Starting song radio turns it off.

- Open an album, artist or playlist and choose **Radio**. Preview the selection, then play it now, play it next or add it to the queue.
- In **Settings → End of queue**, choose **For you**, **Library shuffle** or **Stop**. Press **Z** to set a sleep timer, including the end of this song.
- Playlist names such as `Road/Summer` make collapsible folders in the sidebar. Open **Rules** on a smart playlist to see its conditions and the first songs in server order. Edit rules in Navidrome.
- Choose **Save offline** on an album and confirm. Check the ticks beside the tracks before disconnecting. Interrupted saves resume on launch. Open **Settings → Offline albums** to review or remove them.

Saved albums share the audio cache with playback. Removing an album lets Crinkle reclaim its space. Signing out clears local copies.
Keep the original files on your server. System cache cleanup can also remove local audio.

## Lyrics

By default, Crinkle asks Navidrome first. If the playing song has no lyrics there, Crinkle searches LRCLIB and NetEase
by title and lead artist. Album and track length help choose a match on your device. The Lyrics tab names
the online source. Click a timed line to seek.

Open **Settings → Online lyrics** to choose sources. SimpMusic and Genius are optional. Turn all four off
for **Server only**. Restoring a paused queue won't search online until you play the song or click **Find online**.

Press **Shift+L** or click the source in Lyrics to search by title and artist. Choose a result or adjust the timing in 100 ms steps.
Crinkle remembers your choice for that recording on this account. Disabling a source suspends its saved choices.
**Reset** restores automatic matching and the original timing.

## Read on

- [docs/DESIGN.md](docs/DESIGN.md): what it should be, and what was decided
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md): the packages, and what each may know
- [docs/FEDORA.md](docs/FEDORA.md): the Fedora package, and how a version is released
- [docs/PERFORMANCE.md](docs/PERFORMANCE.md): measured beside Feishin, misses included
- [Lyric sources and features inspired by Feishin](docs/FEISHIN.md)
- [docs/ACCEPTANCE.md](docs/ACCEPTANCE.md): the checks, and where they stand
- [bench/README.md](bench/README.md): how to measure again

## Good to know

Blood is young, and the encryption behind `https` is its own, not independently audited. Drawing goes through Blood's `ui`
package, which holds some C, and on Linux through wgpu-native, which is Rust. Everything in this repository that ends up in the program is Blood.

## Licence

[MIT](LICENSE). What Crinkle ships from others keeps its own: [packaging/licenses](packaging/licenses) and the `OFL.txt` files beside the fonts.
