# Architecture

Blood 0.0.22 workspace. Everything we write is Blood. The only foreign code is what an operating system or the Blood
`ui` package requires: ALSA/PipeWire's ALSA front end, AudioToolbox/CoreAudio, AppKit/MediaPlayer, and `ui`'s own host.
The visualiser's `pane` speaks to the X server, libwayland and QuartzCore. We call those through `extern service` from Blood; we add no C, no Objective-C, no JavaScript.

| Package | Owns | May depend on |
|---|---|---|
| `nav`   | Navidrome: sign in, OpenSubsonic + native API, models, retry, reauth, range streaming | http, tls, std.json |
| `sound` | FLAC streaming decode, WAV, ring buffer, gapless engine, waveform peaks, ALSA + CoreAudio outputs | flac, audio |
| `taste` | Pure: shuffle, rings, mixes, radio ordering, local search. No clock, no random, no I/O: all are arguments | nothing |
| `viz`   | Pure: PCM in, analysis and dot fields out. No I/O, clock or random | std |
| `pane`  | One moving picture on a surface of its own over the window: X11, Wayland, macOS | objc |
| `store` | Disk: library snapshot, cover cache, song cache, settings, session (0600), all atomic writes, versioned | std |
| `desk`  | OS edges: MPRIS over D-Bus (pure Blood wire protocol), macOS now playing + media keys, single instance | objc |
| `core`  | The player without a window: session, library sync, queue, prefetch, plays, workers. Commands in, snapshots and events out | nav, sound, taste, store, desk |
| `mock`  | Test only: a Navidrome stand-in with an invented library, generated audio and faults on demand | http, flac |
| `app`   | View state, messages, views, image pipeline, `main`. Talks to `core` only | core, viz, pane, ui, image |

**No C of ours.** `app/stand_in.blood` stands in for two functions of libxkbcommon, one of libxcb and two of libwayland (keys by their
place, the minimised window, the window's own name for the `pane`): `@c_fn("name")` with the library's name replaces the function for the whole program once its address is asked for with
`@c_symbol` (`stand_in()`, the first thing each `main` does; without that Blood may leave the function out, and nothing complains). The
library's own one is found with `dlsym(RTLD_NEXT)` and called through an `@indirect` operation. Blood refuses `-Wl,--wrap` in `ld_flags`.
What they have to know from the window (is a letter text, is the window hidden) are a few notes in our own memory that `putenv` made part of
the environment, which POSIX allows to change in place: found by name, a missing one reads as "no" or "none", nothing unsafe, no number to guess.

The C that is left in the shipped program is inside Blood's `ui` package, unchanged. Linux: `linux/shell_linux.c` (which takes in
`x11_linux.c` and `wayland_linux.c`), `wgpu_linux.c`, `text_linux.c`, `a11y_linux.c`, `protocols_linux.c` (the tables wayland-scanner made) and
`wayland_stubs.c`; the same file holds wgpu-native, which is Rust. macOS: `linux/wayland_stubs.c` and the Objective-C `mac/shell_mac.m`, `metal_mac.m`, `a11y_mac.m`.
`scripts/build-linux.sh` adds ten jumps in assembler that pick the old versions of ten functions of libm.

## Known limits
- `https` is Blood's own TLS, which nobody has audited independently.
- `ui` on Linux: no input method on X11, only left click and the vertical wheel, selected text in a fixed blue, and black for 40 to
  120 ms when the size of everything is changed on X11.
- `ui` draws and presents the whole window for every change. The visualiser goes around that with a `pane`, but not while something
  lies over it or moves, and not where the display has none to give.
- On Wayland the compositor's own work for each picture stays, however small it is.
- On X11 the graphics driver reads the window's connection while a frame is on its way and may take a click with it without waking anybody.
  `Host.turn` therefore looks every 10 ms for 400 ms after any input and 60 ms after a drawn frame; `longest_sleep` in `app/host.blood`.
- A covered window on X11 goes on drawing its visualiser; a minimised one stops.
- If the server holds a new playlist back for a long time and the app is quit and started meanwhile, the playlist can be made more than once.
- The first song at a rate the Mac has not played yet starts after 80 to 420 ms.
- `blood lint` can't take `app`, `core` and `desk` as a whole: it refuses 7 definitions of the external `objc` package.

- The network is IPv4 only: Blood's `http` asks for no other addresses. No proxy is used, whatever `http_proxy` says. HTTP/1.1, TLS 1.3 only.
  Certificates come from the system's own store. All of this is the package's; none of it is small enough to work around here.
- What a server that is not Navidrome lacks is missing here too: news from other players come with the next look (15 minutes), plays and
  ratings made elsewhere within a day, smart playlists can't be told from others.

## What is kept, and until when
Everything lies in a folder per account (a hash of server and user, 0700, files 0600). The cache folder has a `CACHEDIR.TAG`, on macOS it is
`~/Library/Caches`; anybody may empty it at any time, also while music plays: it is made anew within moments.

| What | Named by | Room | Asked again |
|---|---|---|---|
| Library, playlists | account | one file | small questions at every look, see below |
| Songs | id, with size and date of the file; converted ones apart | a quarter of what is free after a spare (a fiftieth of the disk, 1 to 5 GiB), 32 GiB at most, and half a GiB as long as more than 2 GiB are free; measured before every song | another size or date: fetched anew. The ETag of a part goes along as `If-Range` |
| Covers | id and size, 64, 300 or 600 | 256 MB, the least used go; none on a disk with less than 64 MB free | when a song of it changes, and once a day after it was shown (`If-None-Match`); without an ETag after 30 days. None at all: 7 days |
| Cover textures | id, size, look | 64 MB, 224 pictures | what the disk got anew; the old one stays on show until then |
| Waveforms | id and version of the file | 32 MB | never |
| Words | id and version of the file | 16 MB together with the two below | after a day; without a server the old ones do |
| Artists: songs, who is alike; songs alike | id | | after 7 days, nothing found after an hour |
| What the server can do (OpenSubsonic extensions) | account | | after a day |
| Search | not kept, it is done here | | |

**Songs** leave by when they were last played, and some count as played later: with a star 90 days, with five stars 60, with four 30, for every play
one (50 at most), next in the queue 30 days and six hours less for each place after. The playing one and the two after it never go. Once the next
song is here, up to five after it or 20 minutes are fetched, one at a time, and none of them pushes out one that comes sooner. An older version's setting of 4 GiB
was nobody's choice and counts as none.

A converted song has no length until it is over, so room is made for a megabit a second, and it is not kept when it outgrows what may be had. A
converter that dies in the middle ends its answer like one that is done: the frames at the end tell how far the music goes. When more than 2 s
are missing the song is asked for again and goes on where it stood; when it ends there once more, that is all there is, and it is
kept only if no more than a tenth is missing, because libraries guess lengths too. While a song comes, every 8 MB somebody looks whether the disk got tight.

**The library** is on show from the disk before anything is asked. Then: `getScanStatus`, one star, one play and the ratings. When a scan
moved, the first 100 songs by date of entry and by date of writing are read, further only while they are news, and the number of songs must
come out right; else, after a full scan, or once a day when it moved, all of it is read. A song that is gone keeps its row and is marked.
Without Navidrome's own API it is `getIndexes` with `ifModifiedSince`, the stars, and all of it when that says so or a day later.

**Without the server** the songs that are here are played and the queue passes over the others; those are dimmed in every list. Plays, stars
and edits wait in the state folder, which is no cache, and go out once. The mind asks for what is here when it hears of the trouble, so the
answer can't come before the question.

**Signing out** deletes library, songs, covers, words and queue of that account. What the server was not told yet stays for its owner. A session
the server ends by itself deletes nothing. Caches of accounts that nobody opened for 90 days go.

**No page for this.** A number of megabytes is a question put to the listener that the disk can answer better: the songs shrink when room gets
tight and never take the last of it. The one wish that is left, to leave nothing behind, is signing out.

## Threads
UI thread draws and runs `on`, never blocks, never decodes, never touches the network. The painter makes the visualiser's pictures and shows
them by itself while a `pane` is up (`docs/interfaces/pane.md`), else hands them to the window. Workers get jobs by channel and answer by
channel plus a wake. The decoder fills a lock-free ring. The output thread reads it, applies optional spatial stereo,
volume and fades, and sends frames to the device. Processing the samples takes no locks, allocations or I/O.

## Non-FLAC files
`stream?format=raw` for FLAC and WAV. Anything else asks the server for `format=flac` (Navidrome transcodes; no byte ranges, seek
with `timeOffset`; a server that can't do that is read from the start up to the place). So one decoder path plays the whole library and there is no codec zoo.

## Reliability
A failed request retries with jittered backoff; a song that can't play is marked and skipped, never stops the queue. The server answers
errors with HTTP 200 and an XML/JSON body: anything that is not audio is an error. Queue and position survive a crash (saved locally at
most every 5 s and on change) and sync with `savePlayQueueByIndex`. Plays are kept in an outbox until the server took them.
No password is stored; the session (JWT, Subsonic salt + token) is, with mode 0600. TLS certificates are always verified.
Tokens never appear in logs or error text. An https server may never redirect us to http.
