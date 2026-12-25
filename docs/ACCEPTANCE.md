# Acceptance

What people report about the players they use, turned into checks for ours. Read on 25 December 2026.

## What people report

1,603 defect reports from four public trackers, all states, 2022 to now: Feishin 1,045, Supersonic 360, Submariner (macOS) 109,
Aonsoku 89. Feature requests, translations, packaging chores, casting, Discord and Docker reports are left out where the tracker tells them
apart. Reports were sorted by title with a word list and then corrected by hand; 840 fit a theme below, the rest are one-off or belong
to other servers. A report can count in two themes. So the numbers rank the themes; they are not exact. *Talk* is comments plus reactions.
F is Feishin, S Supersonic, A Aonsoku, Su Submariner, FD a Feishin discussion.
For about 110 reports the opening text was read too, the rest by title only. The 294 discussions at Feishin and Supersonic
were gone through by title and are not counted.

| Theme | Reports | F / S / A / Su | Talk | Clearest report |
| --- | ---: | --- | ---: | --- |
| Crash, freeze, blank window | 118 | 46 / 55 / 11 / 6 | 533 | [S560](https://github.com/supersonic-app/supersonic/issues/560): the window stays frozen after a visit to another workspace |
| Playback stops, does not start or does not go on | 98 | 74 / 12 / 7 / 5 | 561 | [F1063](https://github.com/jeffvli/feishin/issues/1063): the next song never starts unless the list was started one particular way |
| Sign-in, session, connection | 82 | 49 / 19 / 3 / 11 | 420 | [F2736](https://github.com/jeffvli/feishin/issues/2736): a slow server at start costs you the saved login |
| Cover art wrong, missing or reloading | 82 | 57 / 17 / 0 / 8 | 216 | [S736](https://github.com/supersonic-app/supersonic/issues/736): covers land on the wrong albums after going back |
| Queue, order, shuffle, repeat | 73 | 59 / 9 / 2 / 3 | 189 | [F1855](https://github.com/jeffvli/feishin/issues/1855): after a skip, the song you see is not the song you hear |
| Lyrics | 64 | 51 / 6 / 7 / 0 | 180 | [F896](https://github.com/jeffvli/feishin/issues/896): lines stay behind after a seek |
| Will not launch, install or update | 59 | 33 / 17 / 5 / 4 | 352 | [S1030](https://github.com/supersonic-app/supersonic/issues/1030): the download lacks a library it needs |
| Media keys, desktop media controls | 52 | 42 / 8 / 2 / 0 | 190 | [F2650](https://github.com/jeffvli/feishin/issues/2650): keys go dead after a skip while paused |
| Window, scaling, Wayland | 46 | 21 / 21 / 4 / 0 | 175 | [F1271](https://github.com/jeffvli/feishin/issues/1271): wrong scale on the second monitor |
| Wrong or lost plays (scrobbles) | 34 | 24 / 6 / 3 / 1 | 99 | [F1274](https://github.com/jeffvli/feishin/issues/1274): the last song of a queue is never counted |
| Search | 32 | 14 / 15 / 2 / 1 | 96 | [F472](https://github.com/jeffvli/feishin/issues/472): a song played from search leaves nothing behind it |
| Quitting, tray, second copy | 31 | 22 / 8 / 1 / 0 | 100 | [F2760](https://github.com/jeffvli/feishin/issues/2760): one stuck request stops the music and blocks quitting |
| Large libraries, slow lists | 29 | 21 / 5 / 2 / 1 | 126 | [F2611](https://github.com/jeffvli/feishin/issues/2611): seconds of freeze per page with thousands of playlists |
| Volume and ReplayGain | 24 | 18 / 4 / 2 / 0 | 84 | [F1576](https://github.com/jeffvli/feishin/issues/1576): loudness jumps where two songs meet |
| Seeking, progress, waveform | 20 | 18 / 1 / 1 / 0 | 65 | [F2083](https://github.com/jeffvli/feishin/issues/2083): fast repeated seeks land on the same spot |
| Suspend, screen off, locked | 20 | 13 / 7 / 0 / 0 | 91 | [F2497](https://github.com/jeffvli/feishin/issues/2497): opening the lid starts music nobody asked for |
| Audio device, sample rate | 17 | 12 / 5 / 0 / 0 | 54 | [S386](https://github.com/supersonic-app/supersonic/issues/386): unplugging headphones loses the song |
| Missing characters | 14 | 2 / 11 / 1 / 0 | 67 | [S57](https://github.com/supersonic-app/supersonic/issues/57): Chinese, Japanese and Korean names are not readable |
| Keys and typing | 14 | 10 / 2 / 1 / 1 | 39 | [F1925](https://github.com/jeffvli/feishin/issues/1925): a space in the search box pauses the music |
| CPU, GPU, memory | 13 | 7 / 6 / 0 / 0 | 49 | [F1832](https://github.com/jeffvli/feishin/issues/1832): about a third of a core used while doing nothing |
| Queue or place lost by a restart | 12 | 10 / 2 / 0 / 0 | 25 | [F427](https://github.com/jeffvli/feishin/issues/427): the queue is empty after a normal restart |
| Gaps, cut joins | 9 | 8 / 0 / 1 / 0 | 59 | [F2570](https://github.com/jeffvli/feishin/issues/2570): the end of a song is cut off before the next one |

90 of these are about macOS: builds the system calls damaged ([F104](https://github.com/jeffvli/feishin/issues/104)), the local network permission ([F1891](https://github.com/jeffvli/feishin/issues/1891)), Cmd+Q ([F2755](https://github.com/jeffvli/feishin/issues/2755)), Music.app opening on
the pause key ([F1704](https://github.com/jeffvli/feishin/issues/1704)), a crash when AirPods go ([S1042](https://github.com/supersonic-app/supersonic/issues/1042)), a window that stops drawing after the display slept ([S1064](https://github.com/supersonic-app/supersonic/issues/1064)).
Few people report CPU and memory, but the threads are long, and discussions repeat them (7 GB in a player left running: [FD939](https://github.com/jeffvli/feishin/discussions/939)).

What it says about design: most stops, wrong songs, wake-up surprises and leftover processes come from two programs, the window and a separate
player process, disagreeing about what plays. We have one process and one engine. The checks below make sure we don't rebuild the problem
inside it: **the engine's position is the only truth, and the window only shows it.**

## The checks

In order of how often people hit the problem. **auto**: runs in `blood test`. **run**: a script drives the built app or a real system and decides.
**look**: a person looks. "Mock" is our stand-in server; "server" is a throwaway Navidrome with invented songs, never somebody's account.
★ = blocks a release.

### Crash, freeze, blank window

| # | Do | Passes when | How | Seen in |
| ---: | --- | --- | --- | --- |
| 1 ★ | Send 100,000 random messages from fixed seeds to the app and core, with empty playlists, one-song albums and an empty library among the data. | No panic; every page draws after every message; the queue still satisfies its own `fault` check. | auto | [S607](https://github.com/supersonic-app/supersonic/issues/607) [A131](https://github.com/victoralvesf/aonsoku/issues/131) |
| 2 ★ | 8 hours of playing with random clicks and keys while the mock drops, delays and garbles 5% of its answers. | Same process at the end; silence never longer than a fault explains; no stuck page. | run | [F2427](https://github.com/jeffvli/feishin/issues/2427) [S497](https://github.com/supersonic-app/supersonic/issues/497) |
| 3 ★ | For every optional field in each server answer: leave it out, send null, send an empty text, send the wrong type. | Library, lists, lyrics and player bar draw; the missing part and its separator are gone; nothing else is lost. | auto | [A90](https://github.com/victoralvesf/aonsoku/issues/90) [S748](https://github.com/supersonic-app/supersonic/issues/748) |
| 4 ★ | While music plays, leave the window on another workspace, minimised, and behind a full-screen app for 10 minutes each. Come back. GNOME, KDE, macOS. | The first frame you see is current: song, time and lyric line are right without a click or resize. | look | [S560](https://github.com/supersonic-app/supersonic/issues/560) [S1064](https://github.com/supersonic-app/supersonic/issues/1064) |

### Playback stops, does not start or does not go on

| # | Do | Passes when | How | Seen in |
| ---: | --- | --- | --- | --- |
| 5 ★ | Start a song from every place that can: hero, row, search result, album cover, ring, playlist, Up next, media key. | Sound starts, the rest of that list is queued behind it in the order shown, and song two starts by itself. | auto | [F1063](https://github.com/jeffvli/feishin/issues/1063) [F550](https://github.com/jeffvli/feishin/issues/550) |
| 6 ★ | Play 30 short songs of known length into a capturing output. | Every frame of every song comes out exactly once, in order. No song skipped, repeated, or cut at the end. | auto | [F2532](https://github.com/jeffvli/feishin/issues/2532) [A465](https://github.com/victoralvesf/aonsoku/issues/465) [A366](https://github.com/victoralvesf/aonsoku/issues/366) |
| 7 ★ | Cut the connection at 1%, 50% and 99% of a song; bring it back after 1, 5 and 30 s. | Same song goes on at the exact frame. With enough buffered nothing is heard. It is never treated as the end of the song. | auto | [F1779](https://github.com/jeffvli/feishin/issues/1779) [Su139](https://github.com/SubmarinerApp/Submariner/issues/139) |
| 8 ★ | Queue good songs around bad ones: 404, 403, HTTP 200 with an error body, HTML, zero bytes, half a FLAC, noise. | Bad rows are marked with the right line; the next good song starts within 2 s of the last failed try; exactly the bad ones are missing. | auto | [F2278](https://github.com/jeffvli/feishin/issues/2278) [F2379](https://github.com/jeffvli/feishin/issues/2379) |
| 9 | Stream converted songs with no length, a length that is too long, and one that is too short. | Song plays to its last frame and the next one starts. | auto | [A477](https://github.com/victoralvesf/aonsoku/issues/477) |
| 10 ★ | Play FLAC at 16, 24 and 32 bit, 44.1 to 192 kHz, mono to 5.1, with an ID3 block in front, and WAV; MP3, AAC, ALAC, Opus and Vorbis through the server. | Each plays from start to end with the right length. Anything we can't decode is marked, not silent. | auto | [F1287](https://github.com/jeffvli/feishin/issues/1287) [S536](https://github.com/supersonic-app/supersonic/issues/536) [Su176](https://github.com/SubmarinerApp/Submariner/issues/176) |
| 11 ★ | Cold start, then click a song at once. 50 times, on PipeWire, plain ALSA and macOS. | Sound every time, within the target in DESIGN. The first press is never lost. | run | [F210](https://github.com/jeffvli/feishin/issues/210) [F371](https://github.com/jeffvli/feishin/issues/371) |

### Sign-in, session, connection

| # | Do | Passes when | How | Seen in |
| ---: | --- | --- | --- | --- |
| 12 ★ | Start, and renew the session, while the server answers 500, 502, 503, 429, an HTML page, or nothing. | Session file untouched; library from disk usable; signed in again without a hand once the server is back. Only a clear "wrong credentials" shows sign in. | auto | [F2736](https://github.com/jeffvli/feishin/issues/2736) [F1028](https://github.com/jeffvli/feishin/issues/1028) [F2732](https://github.com/jeffvli/feishin/issues/2732) |
| 13 ★ | Let the session expire while 12 requests are under way, while paused overnight, and during a song. | One renewal, every request succeeds after it, no gap in the music, nothing shown. | auto | [F1739](https://github.com/jeffvli/feishin/issues/1739) [F1623](https://github.com/jeffvli/feishin/issues/1623) |
| 14 | Sign in with: no scheme, trailing slash, sub-path, port, bare IPv4 and IPv6; names and passwords with spaces, `&+#%/"`, Cyrillic, Japanese, and the word `null`. | All sign in, stream and show covers. | auto | [F841](https://github.com/jeffvli/feishin/issues/841) [F1978](https://github.com/jeffvli/feishin/issues/1978) [F2739](https://github.com/jeffvli/feishin/issues/2739) |
| 15 ★ | Count failed logins at the mock through start, wake, renewal, 100 covers, and one wrong password. | Zero, except exactly one for the wrong password. Navidrome locks a client out after a handful. | auto | [S1062](https://github.com/supersonic-app/supersonic/issues/1062) |
| 16 | Servers with a self-signed certificate, an expired one, a wrong host, a private CA the system trusts, and a redirect to http. | Only the trusted CA connects. The others show `Secure connection failed`, and no token was sent. | auto | [F785](https://github.com/jeffvli/feishin/issues/785) [S537](https://github.com/supersonic-app/supersonic/issues/537) |
| 17 ★ | macOS, first start, server on the local network. Allow the prompt; on a second Mac account refuse it. | The system asks once. Allowed: it connects without a restart. Refused: `Server unreachable`, no spinner. | look | [F1891](https://github.com/jeffvli/feishin/issues/1891) [F1677](https://github.com/jeffvli/feishin/issues/1677) |

### Cover art

| # | Do | Passes when | How | Seen in |
| ---: | --- | --- | --- | --- |
| 18 ★ | Covers that carry their own album number as a pattern. Scroll 5,000 albums at random speeds, go in and back, with answers arriving out of order. | No drawn cell ever holds another album's cover. | auto | [S736](https://github.com/supersonic-app/supersonic/issues/736) [S90](https://github.com/supersonic-app/supersonic/issues/90) |
| 19 | Scroll the album grid to the end and back twice. | One request per cover and size, a fixed few at a time; requests for covers that left the screen are dropped; a cover already loaded never shows an empty slot again. | run | [F2655](https://github.com/jeffvli/feishin/issues/2655) [S951](https://github.com/supersonic-app/supersonic/issues/951) [Su174](https://github.com/SubmarinerApp/Submariner/issues/174) |
| 20 | Covers: missing, 1 x 1, very wide, transparent, 8000 x 8000, animated, cut short, not an image; then a cover changed on the server. | Memory stays under a fixed limit, no frame is late, the slot is square and plain. The changed cover shows after the next sync. | auto | [F2764](https://github.com/jeffvli/feishin/issues/2764) [F1806](https://github.com/jeffvli/feishin/issues/1806) [S857](https://github.com/supersonic-app/supersonic/issues/857) |

### Queue, order, shuffle

| # | Do | Passes when | How | Seen in |
| ---: | --- | --- | --- | --- |
| 21 ★ | Play a three-disc album whose tracks arrive out of order, and two albums with the same title by different artists. | Disc, then track. Only the chosen album is queued. | auto | [F782](https://github.com/jeffvli/feishin/issues/782) [F287](https://github.com/jeffvli/feishin/issues/287) [F2526](https://github.com/jeffvli/feishin/issues/2526) |
| 22 ★ | 10,000 random skips, steps back, adds, moves, removals and shuffles during playback, also in the last 200 ms of a song. | The marked song is always the one in the output. Editing never interrupts or restarts it. Up next is what then plays. | auto | [F1855](https://github.com/jeffvli/feishin/issues/1855) [F1997](https://github.com/jeffvli/feishin/issues/1997) [F226](https://github.com/jeffvli/feishin/issues/226) |
| 23 ★ | Shuffle a 500-song playlist 2,000 times; use Shuffle all on 50,000 songs. | Every song once before any comes back; every song opens now and then; all of the library is in, not one page of it; no artist twice in a row unless there is no other way. | auto | [F2797](https://github.com/jeffvli/feishin/issues/2797) [F839](https://github.com/jeffvli/feishin/issues/839) [FD1911](https://github.com/jeffvli/feishin/discussions/1911) |
| 24 | Let a queue run out, then an album, then a single song. | Songs that belong follow without a gap. Nothing of the chosen queue is thrown away, and one key press takes you back to it. | auto | [F1359](https://github.com/jeffvli/feishin/issues/1359) [S810](https://github.com/supersonic-app/supersonic/issues/810) |

### Lyrics

| # | Do | Passes when | How | Seen in |
| ---: | --- | --- | --- | --- |
| 25 ★ | Seek, pause, resume, change song and click lines, with a first line at 0:00, two lines at one time, and Bluetooth-like output delay. | The bright line is always the one at the *heard* position. A click at 0:00 goes to 0:00. | auto | [F896](https://github.com/jeffvli/feishin/issues/896) [F1280](https://github.com/jeffvli/feishin/issues/1280) [S809](https://github.com/supersonic-app/supersonic/issues/809) |
| 26 ★ | Skip through 20 songs while lyric answers arrive late and in the wrong order. | A song never shows another song's lines. Old ones are gone in the frame the title changes. | auto | [S370](https://github.com/supersonic-app/supersonic/issues/370) |
| 27 | Lyrics: timed and plain, an offset, several languages, blank lines, a one-word file, a byte-order mark, markup inside, changed on the server. | All lines, readable, in order, offset used; new text after the change. | auto | [F2456](https://github.com/jeffvli/feishin/issues/2456) [F2400](https://github.com/jeffvli/feishin/issues/2400) [F1342](https://github.com/jeffvli/feishin/issues/1342) |
| 28 | Scroll by hand during a song. Then a line of 200 letters, and one word with no spaces. | It stays where you put it, and glides back when you click a line or the next song starts. Long lines wrap; nothing leaves the column. | look | [A154](https://github.com/victoralvesf/aonsoku/issues/154) [F683](https://github.com/jeffvli/feishin/issues/683) |

### Launch, install, update

| # | Do | Passes when | How | Seen in |
| ---: | --- | --- | --- | --- |
| 29 ★ | Start with the network off, the server off, a server that accepts and stays silent, and the internet gone while the server on the LAN is up. | Same time to first frame and usable library as online. Cached songs play. The LAN case behaves as if nothing happened. | run | [F2521](https://github.com/jeffvli/feishin/issues/2521) [F1630](https://github.com/jeffvli/feishin/issues/1630) [F2306](https://github.com/jeffvli/feishin/issues/2306) |
| 30 ★ | Fresh Fedora, Ubuntu LTS, Debian and Arch, with and without a GPU, with no developer packages. | Opens and plays. Everything it loads is listed in the package or found. If no window can open, one line on stderr and exit code 1. | run | [S1030](https://github.com/supersonic-app/supersonic/issues/1030) [S289](https://github.com/supersonic-app/supersonic/issues/289) [S419](https://github.com/supersonic-app/supersonic/issues/419) |
| 31 ★ | Download the macOS build with a browser on Intel and Apple silicon, on the oldest and newest macOS we name. | Double click opens it. No "damaged", no terminal command, no microphone or accessibility prompt. | look | [F104](https://github.com/jeffvli/feishin/issues/104) [F1813](https://github.com/jeffvli/feishin/issues/1813) [F1817](https://github.com/jeffvli/feishin/issues/1817) |
| 32 ★ | For each file we store: empty it, cut it, flip bytes, take one from an older and a newer version, make the folder read-only, fill the disk. | It starts. Only the damaged part is lost and fetched again. Unsent plays and the session survive everything else. | auto | [S507](https://github.com/supersonic-app/supersonic/issues/507) [A131](https://github.com/victoralvesf/aonsoku/issues/131) |

### Media keys and desktop controls

| # | Do | Passes when | How | Seen in |
| ---: | --- | --- | --- | --- |
| 33 ★ | With `playerctl` and `busctl`: play, pause, next, previous, seek, set position, volume, read everything. While playing, paused, right after a skip while paused, after 50 songs, after the bus restarts. | Each works within 100 ms; one press is one step; status, length, cover, position and the seek signal are right every time. | run | [F2650](https://github.com/jeffvli/feishin/issues/2650) [F1747](https://github.com/jeffvli/feishin/issues/1747) [F678](https://github.com/jeffvli/feishin/issues/678) [S220](https://github.com/supersonic-app/supersonic/issues/220) |
| 34 ★ | Keyboard media keys, Bluetooth headset buttons, the desktop's media panel and lock screen, macOS Control Centre and the media row of a Mac keyboard. | All control us, also with the window hidden. Title, artist and cover are shown. Music.app does not open. | look | [F1704](https://github.com/jeffvli/feishin/issues/1704) [F204](https://github.com/jeffvli/feishin/issues/204) [F908](https://github.com/jeffvli/feishin/issues/908) |

### Window, scaling, Wayland

| # | Do | Passes when | How | Seen in |
| ---: | --- | --- | --- | --- |
| 35 ★ | 100, 125, 150 and 200% on Wayland, X11 and macOS; drag between two monitors with different scales. | Same physical size as other apps, sharp text and hairlines, clicks land where they look, no jump in size. | look | [F1271](https://github.com/jeffvli/feishin/issues/1271) [S503](https://github.com/supersonic-app/supersonic/issues/503) [S708](https://github.com/supersonic-app/supersonic/issues/708) |
| 36 | Every page at 960 x 600, 1099, 1100, 1280 x 800, 3840 x 2160 and a very tall window. | Nothing overlaps or leaves the window; the last row can be scrolled fully clear of the player bar. | auto | [S165](https://github.com/supersonic-app/supersonic/issues/165) [F1116](https://github.com/jeffvli/feishin/issues/1116) [F1774](https://github.com/jeffvli/feishin/issues/1774) |
| 37 | Move, resize, quit, start: ten times. Then quit on a second monitor, unplug it, start. | Same size to the point, no drift. Always on a screen that exists. | run | [F1232](https://github.com/jeffvli/feishin/issues/1232) [F2265](https://github.com/jeffvli/feishin/issues/2265) |
| 38 | Look at dock, task switcher and window rules on GNOME, KDE and macOS. | One entry, our name and our icon. The window's app id equals the desktop file's name. | look | [S980](https://github.com/supersonic-app/supersonic/issues/980) [S247](https://github.com/supersonic-app/supersonic/issues/247) [F2118](https://github.com/jeffvli/feishin/issues/2118) |

### Plays

| # | Do | Passes when | How | Seen in |
| ---: | --- | --- | --- | --- |
| 39 ★ | Play fully; seek to the end; pause and resume ten times; skip before and just after the mark; play the same song twice; last song of a queue; a one-song queue. | One play once half the song, or 4 minutes, was really *heard*. Seeking earns nothing. Each case credits the right song, at the time it started. | auto | [F2010](https://github.com/jeffvli/feishin/issues/2010) [S362](https://github.com/supersonic-app/supersonic/issues/362) [F1274](https://github.com/jeffvli/feishin/issues/1274) [S578](https://github.com/supersonic-app/supersonic/issues/578) |
| 40 ★ | Play 20 songs offline, kill the app between sending a play and its answer, start again online. | The server has 20 plays with their real times. None missing, none twice. | auto | [F277](https://github.com/jeffvli/feishin/issues/277) [F1213](https://github.com/jeffvli/feishin/issues/1213) |
| 41 | The same 20 songs against a real server, then compare its counts and "now playing" with what was heard. | Equal. "Now playing" follows within 2 s of a song change, a pause and a seek, and ends when we do. | run | [F1291](https://github.com/jeffvli/feishin/issues/1291) [F2131](https://github.com/jeffvli/feishin/issues/2131) [F316](https://github.com/jeffvli/feishin/issues/316) |

### Search

| # | Do | Passes when | How | Seen in |
| ---: | --- | --- | --- | --- |
| 42 ★ | Type, delete and retype fast. Search with accents left out, other case, words swapped, half words, Japanese, Cyrillic, one letter, an apostrophe. | Results always belong to the text in the field; each key within the search budget; the obvious hit is on top. | auto | [S161](https://github.com/supersonic-app/supersonic/issues/161) [F1386](https://github.com/jeffvli/feishin/issues/1386) [S580](https://github.com/supersonic-app/supersonic/issues/580) |

### Quitting and second copies

| # | Do | Passes when | How | Seen in |
| ---: | --- | --- | --- | --- |
| 43 ★ | Ctrl+Q (Cmd+Q) straight after launch, on every page, in the search and password fields, in now playing, in full screen, on a Russian keyboard, during a hung request, with a stuck sound device. | Gone within 1 s, exit code 0, silent, no process or lock left; place and plays saved. | run | [F2755](https://github.com/jeffvli/feishin/issues/2755) [F2376](https://github.com/jeffvli/feishin/issues/2376) [F2760](https://github.com/jeffvli/feishin/issues/2760) [F4](https://github.com/jeffvli/feishin/issues/4) |
| 44 ★ | Start it again while it runs: same workspace, other workspace, minimised. Start two at the same moment. Start after a kill. | The first window comes forward, the second copy is gone within 100 ms, the music doesn't notice. After a kill it starts normally. | run | [F62](https://github.com/jeffvli/feishin/issues/62) [F145](https://github.com/jeffvli/feishin/issues/145) [F2258](https://github.com/jeffvli/feishin/issues/2258) |

### Large libraries

| # | Do | Passes when | How | Seen in |
| ---: | --- | --- | --- | --- |
| 45 ★ | Mock with 200,000 songs, 20,000 albums, 5,000 playlists and one playlist of 20,000 songs. Sync, open every page, play it, shuffle it. | Every page and the rail within the frame budget; no answer is waited for as one giant request; memory within the target. | run | [F1575](https://github.com/jeffvli/feishin/issues/1575) [F2611](https://github.com/jeffvli/feishin/issues/2611) [S902](https://github.com/supersonic-app/supersonic/issues/902) [A242](https://github.com/victoralvesf/aonsoku/issues/242) |
| 46 | Drag the scroll bar to random places and to the end, during a sync too. | Row n shows song n. The end is the last song, nothing beyond it. The count equals the server's. No order shuffling while loading. | auto | [F5](https://github.com/jeffvli/feishin/issues/5) [F53](https://github.com/jeffvli/feishin/issues/53) [S37](https://github.com/supersonic-app/supersonic/issues/37) |

### Volume and ReplayGain

| # | Do | Passes when | How | Seen in |
| ---: | --- | --- | --- | --- |
| 47 ★ | Capture joins between songs with different gains, no gain, and a gain that would clip; restart at 30% volume; mute; change volume while paused. | The new gain starts on the new song's first frame. No click, no jump, no clipping. The first sample after a restart is already at 30%. | auto | [F1576](https://github.com/jeffvli/feishin/issues/1576) [F1230](https://github.com/jeffvli/feishin/issues/1230) [F325](https://github.com/jeffvli/feishin/issues/325) [S292](https://github.com/supersonic-app/supersonic/issues/292) |

### Seeking and the bars

| # | Do | Passes when | How | Seen in |
| ---: | --- | --- | --- | --- |
| 48 ★ | Seek to 0, into the unbuffered part, to the last second and past the end; press → 20 times fast; do it on FLAC and on a converted song, playing and paused. | Lands within 50 ms of the target; 20 presses move 20 steps; past the end is the next song; paused stays paused; song length stays right. | auto | [F2083](https://github.com/jeffvli/feishin/issues/2083) [F2060](https://github.com/jeffvli/feishin/issues/2060) [F2603](https://github.com/jeffvli/feishin/issues/2603) |
| 49 | Watch the bars for each format, an hour-long song and a server that ignores ranges. | They fill in for all, from the same download as the sound: no second request for the song. The bar itself never disappears and always seeks. | run | [F1336](https://github.com/jeffvli/feishin/issues/1336) [F1626](https://github.com/jeffvli/feishin/issues/1626) [F2553](https://github.com/jeffvli/feishin/issues/2553) |

### Suspend, screen off

| # | Do | Passes when | How | Seen in |
| ---: | --- | --- | --- | --- |
| 50 ★ | Suspend with `rtcwake` for 1 minute and for a night: while playing, while paused, and in an uncached song; wake on another network. | Paused stays silent. Playing pauses before sleep at its place. The first press of play sounds within 2 s of the network, from the same second. | run | [F2497](https://github.com/jeffvli/feishin/issues/2497) [F2804](https://github.com/jeffvli/feishin/issues/2804) [F2615](https://github.com/jeffvli/feishin/issues/2615) |
| 51 ★ | Play for an hour with nobody at the machine; then pause and leave it. | The screen may dim and lock, the machine stays awake and the music goes on. Paused, it is free to sleep. | look | [F2432](https://github.com/jeffvli/feishin/issues/2432) [F2533](https://github.com/jeffvli/feishin/issues/2533) [S617](https://github.com/supersonic-app/supersonic/issues/617) |

### Audio device, sample rate

| # | Do | Passes when | How | Seen in |
| ---: | --- | --- | --- | --- |
| 52 ★ | While playing and while paused: change the default output, unplug a USB DAC, drop and reconnect Bluetooth, restart PipeWire, start with no device. | A chosen new output is followed within 1 s. A lost one pauses instead of blaring from the speakers; play then works. Place kept, no crash. | run | [S386](https://github.com/supersonic-app/supersonic/issues/386) [S1042](https://github.com/supersonic-app/supersonic/issues/1042) [F2345](https://github.com/jeffvli/feishin/issues/2345) |
| 53 ★ | Queue 44.1, 48, 96 and 44.1 kHz, 16 and 24 bit, on a device that takes them all, with PipeWire allowed to switch rates (it stays at 48 kHz unless told); compare what the device gets with the file. Then stay paused for 5 minutes. | It never stops at the change. At full volume without gain, the samples are identical and the device runs at the file's rate. Paused, there are no underruns and other apps can use the device. | run | [S483](https://github.com/supersonic-app/supersonic/issues/483) [F2085](https://github.com/jeffvli/feishin/issues/2085) [F1865](https://github.com/jeffvli/feishin/issues/1865) [S434](https://github.com/supersonic-app/supersonic/issues/434) |

### Missing characters

| # | Do | Passes when | How | Seen in |
| ---: | --- | --- | --- | --- |
| 54 ★ | Invented titles in Japanese, Chinese, Korean, Cyrillic, Greek, Devanagari, Arabic, Hebrew, Thai, with emoji and combining marks, in the table, hero, lyrics and search field. | No boxes where the system has a font. Arabic and Devanagari are joined, right-to-left reads right. Clipping never splits a letter. | look | [S57](https://github.com/supersonic-app/supersonic/issues/57) [S919](https://github.com/supersonic-app/supersonic/issues/919) [S435](https://github.com/supersonic-app/supersonic/issues/435) |

### Keys and typing

| # | Do | Passes when | How | Seen in |
| ---: | --- | --- | --- | --- |
| 55 ★ | In search and in each sign-in field type a space, `s`, `f`, `l`, `r`, `/`, arrows, Ctrl+A, Ctrl+Backspace, a dead key. | They edit the text and do nothing else. Escape gives the keys back to the player. | auto | [F1925](https://github.com/jeffvli/feishin/issues/1925) [F2002](https://github.com/jeffvli/feishin/issues/2002) [S329](https://github.com/supersonic-app/supersonic/issues/329) |
| 56 | All shortcuts on Russian, Greek, German, French and Turkish layouts. Whole app by keyboard only. | Letter shortcuts work on every layout, on the same key as the Latin letter where that layout has none. Focus is always visible. | run | [F2051](https://github.com/jeffvli/feishin/issues/2051) [F2089](https://github.com/jeffvli/feishin/issues/2089) |

### CPU, GPU, memory

| # | Do | Passes when | How | Seen in |
| ---: | --- | --- | --- | --- |
| 57 ★ | Count frames and CPU for 5 minutes each: paused, paused and hidden, playing and hidden, playing with lyrics, playing with a visualiser. | Paused or hidden: zero frames. The others within the targets in PERFORMANCE. No thread wakes without a reason. | run | [F1832](https://github.com/jeffvli/feishin/issues/1832) [S721](https://github.com/supersonic-app/supersonic/issues/721) [F783](https://github.com/jeffvli/feishin/issues/783) |
| 58 ★ | 24 hours of playing, 2,000 page changes, 50,000 covers scrolled past. Memory of process and GPU every minute. | After the first 10 minutes the line is flat. | run | [F1987](https://github.com/jeffvli/feishin/issues/1987) [S31](https://github.com/supersonic-app/supersonic/issues/31) [FD939](https://github.com/jeffvli/feishin/discussions/939) |

### Restart

| # | Do | Passes when | How | Seen in |
| ---: | --- | --- | --- | --- |
| 59 ★ | Quit, kill -9, and pull the power of a virtual machine mid-song; start again, online and offline. Then start another album. | Same queue, order and song, at most 5 s back (30 s after power loss), paused and silent. The new album starts at 0:00. | run | [F427](https://github.com/jeffvli/feishin/issues/427) [F1873](https://github.com/jeffvli/feishin/issues/1873) [F2099](https://github.com/jeffvli/feishin/issues/2099) [F934](https://github.com/jeffvli/feishin/issues/934) |

### Gaps

| # | Do | Passes when | How | Seen in |
| ---: | --- | --- | --- | --- |
| 60 ★ | One tone cut into 12 songs, FLAC and converted, at normal and at bad network speed; also after a seek to 2 s before a join, and in a shuffled queue. | The captured output is the uncut tone: no missing, extra or changed frame at any join of FLAC songs. Converted ones: no gap longer than the file's own padding. | auto | [F2570](https://github.com/jeffvli/feishin/issues/2570) [F1576](https://github.com/jeffvli/feishin/issues/1576) [FD2490](https://github.com/jeffvli/feishin/discussions/2490) |

## Where they stand

As of 25 December 2026, for what the player without a window decides (`core` with `nav`, `sound` and `store`, against `mock`). **holds**: a script or
test asked just this and it passed. **part**: what is named passed, the rest is open. Checks not listed were not decided here.
Trials: `SOAK=… MOCK=… core/soak.sh OUT NAME:@TRIAL:SEED`; faults: `core/soak.sh OUT NAME:kind+kind:SEED`. The place in a song is what the player says, against a clock, with
the sound going nowhere: samples are compared only in `blood test sound`.

| # | State | By |
| ---: | --- | --- |
| 1 | part | Random commands in three kinds of weather with `Mind.fault` after each step (`blood test core`); about 2,000 random clicks and keys in the built app on a hidden screen. Not 100,000. |
| 2 | part | 10 and 14 minutes of random clicks with all 16 faults coming and going, without a window: no crash, hang or growth. Not 8 hours. |
| 3 | part | Fault `field` (left out, null, empty, other type, other number) while playing; every field in `blood test nav`. Not what is drawn. |
| 6 | part | One song of every kind sounds for its whole length (@shapes); every sample in `blood test sound`. Not 30 songs through the whole core into a capture. |
| 7 | holds | @cut: at 1, 50 and 99%, away for 1, 5 and 30 s; never marked, never cut short, on again about 4 s after the server at the latest when it was 30 s. |
| 8 | part | @bad: 404, 403, missing file, error 70, HTML, empty file, noise, 500, a good song between each. Half a file only as a fault among others. The next begins within 2 s of the mark. An empty file takes up to 13 s of tries, which is silence only when the song was not fetched ahead. |
| 9 | holds | @shapes: no length, too long, too short. |
| 10 | part | @shapes: 16/44.1 to 24/192, mono, WAV, and MP3 through the server. MP3, AAC, Opus, Vorbis, WAV and FLAC, two songs each from a real Navidrome: start, a seek to the middle, end. 32 bit, 5.1 and ALAC are open. |
| 12 | holds | @start: 500, 502, 503, 429, HTML, refused, silent, a redirect, an error in a 200. Library from the disk in 8 to 17 ms, session kept, no song marked, well again by itself. |
| 13 | part | @renew: three times under covers, sync, star and skip. Not overnight. |
| 14 | part | @names: trailing slash, sub-path, port, spaces, signs, Cyrillic, Japanese, `null`. No scheme only in `blood test nav`; IPv6 not at all. |
| 15 | holds | @locks: 0 through start, wake, renewal and 100 covers, 1 for one wrong password. |
| 22 | part | Random edits, skips and shuffles, in the tests and in every run. The last 200 ms of a song were not aimed at. |
| 24 | part | Every quiet run ends in songs the player chose; also in `blood test core`. Not the one key press back. |
| 26 | part | No answer with words or bars for another song than the one that plays, in every run since this was checked. Not what is drawn. |
| 29 | part | @start as in 12, and earlier without any network. Not the frame, not the case of a LAN without internet. |
| 32 | part | @files: each file the player writes emptied, halved and with flipped bytes; more in `blood test store`. No read-only folder with the whole player. |
| 39 | part | @plays, and all of thousands of simulated lives. Once in all random runs a song of 1 s heard whole was not counted; not explained. |
| 40 | part | Answers to plays lost, late or refused, and the player killed with -9 five to eight times: each play that was counted is on the server once. Not 20 songs offline in one go. |
| 43 | part | The core is gone 0.2 s after `Quit` at the latest, with every fault. Not the keys, not a stuck device. |
| 45 | part | 200,000 songs: plays, edits and syncs; 430 MB with the test's own books, which is far too much for the target. |
| 48 | holds | @seek, original and converted, at 400 kB/s: 5 targets, back, 20 presses, paused, past the end. Within 50 ms by the clock; to the sample in `blood test sound`. |
| 55 | part | On X11 each of 503 key presses and releases reached the app within 6 ms, 1 ms in the middle. Before this was measured some waited for the next one. |
| 58 | part | 10 minutes: flat after the first three to seven, 42 MB when only listening, 52 MB with random clicks and two malloc arenas, 81 MB with glibc's own choice. |
| 59 | part | kill -9 at random moments, over 500 times: same queue but for an edit of the last 0.3 s, same place but for a seek of the last 0.5 s. Before 05:17 the place could be written into the older list; fixed, then 140 kills and `blood test core` with the check for it. Power loss only in `blood test store`. |

## What the checks decide

The design does not say these yet. The checks assume them; change both together.

- **A play** counts when half the song or 4 minutes were heard, whichever is first.
- **A lost output device** pauses. A changed default is followed.
- **After a restart** nothing plays by itself.
- **Closing the window** quits on Linux. On macOS, the usual way: the window hides, music goes on, the Dock icon brings it back.
- **Before sleep** we pause; after waking we stay paused.
- **When Up next is edited**, what sounds does not change.

## What a daily Feishin user would miss

Votes are thumbs and other reactions on the trackers above, so they show wishes, not use. Request counts are
across all four trackers and include every request that touches the subject.

### Was a must to switch, and is in

| Now there | How |
| --- | --- |
| Put a song in a playlist, take it out, make a new playlist | Drag it onto the rail; Delete on the playlist's page; the plus under the rail. |
| Play next, add to the end, remove and move in Up next | N, Shift+N, Delete, Alt+Up and Alt+Down, or drag. Ctrl+Z takes it back. |
| Go to the album or the artist from a song | Click the name, in a row or in the player bar. |
| Repeat this song | O, or the mark in the player bar. |
| Sort Songs | Click a column. |
| Sign out | Open Settings from the gear or the logo and confirm Sign out. |
| Online lyrics | Prefer Navidrome, check selected sites for the playing song when empty, reject mismatched recordings and discard late answers. Turn off all sites in Settings for server only. |
| Save offline | Save an album, interrupt a transfer, restart and finish it. Disconnect and play the whole album with its server lyrics. Remove it from Settings. |
| Album views | Filter Albums by genre. Open a multi-disc album and check the disc labels where track numbers start again. |
| Queue choices | Preview album and artist radio, then play now, next or last. Compare For you, Library shuffle and Stop after restarting. Use Z to stop after this song. |
| Library navigation | J finds the playing row, including a second copy of a song in the queue. Open shortcuts with ? or Settings. Collapse nested playlist folders and check drag targets. |
| Smart playlists | Inspect nested rules and a read-only preview in server order. Keep unknown clauses and check the cached copy offline. |
| Lyric corrections | Choose a different recording, move words by 200 ms and restart paused. Play, disable the provider, re-enable it, then reset. |
| Appearance | Change the palette and scale in Settings and verify both persist. |

### Nice

| Missing | Why |
| --- | --- |
| Star an album or an artist | Navidrome stores it, and Feishin users have such stars already. |
| Choose the output device | People with a DAC want one device for music. The system setting covers most. |
| Small window or mini player | [F1601](https://github.com/jeffvli/feishin/issues/1601) and [F347](https://github.com/jeffvli/feishin/issues/347), 51 votes. The media panel covers half. Lowering our 960 x 600 minimum would cover more. |
| Choose which libraries to use | [F715](https://github.com/jeffvli/feishin/issues/715), 29 votes. Only for servers with several. |
| Extra request headers or a client certificate | For servers behind a login proxy ([F1995](https://github.com/jeffvli/feishin/issues/1995), [F1720](https://github.com/jeffvli/feishin/issues/1720)). Those people can't connect at all without it. |
| Mouse back button | Small, and missed every day. The mouse button needs work in Blood's window host. |

### Deliberately not

| Missing | Why |
| --- | --- |
| Equaliser, crossfade, speed | We play the record as it is. A system equaliser works for every app. |
| ReplayGain settings | Always on, always right. A switch would be an admission. |
| Transcoding or quality menu | One path: the original. |
| Internet radio and podcasts | Another product, and "radio" here already means songs that belong. |
| Casting, UPnP, server jukebox | Each brings its own clock, gaps and bugs. The system's outputs are enough. |
| Discord status, share links, remote control page | Social and server features. The desktop media interface feeds the tools that want them. |
| Tag editing, smart playlist editor | Navidrome's own page does it. We play the result. |
| Folder view | The library is made of tags. Files are the server's business. |
| Jellyfin and other servers, several at once | One server done well is the whole point. |
| Tray icon, start hidden | GNOME has no tray, and trays cause a good share of the quitting reports. Media keys and a second launch do the work. |
| Shortcut editor, layout editor, home page editor | One good arrangement instead of a settings page. |
