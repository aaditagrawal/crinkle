# Architecture

Blood 0.0.22 workspace. Everything we write is Blood. The only foreign code is what an operating system or the Blood
`ui` package requires: ALSA/PipeWire's ALSA front end, AudioToolbox/CoreAudio, AppKit/MediaPlayer, and `ui`'s own host.
We call those through `extern service` from Blood; we add no C, no Objective-C, no JavaScript.

| Package | Owns | May depend on |
|---|---|---|
| `nav`   | Navidrome: sign in, OpenSubsonic + native API, models, retry, reauth, range streaming | http, tls, std.json |
| `sound` | FLAC streaming decode, WAV, ring buffer, gapless engine, waveform peaks, ALSA + CoreAudio outputs | flac, audio |
| `taste` | Pure: shuffle, rings, mixes, radio ordering, local search. No clock, no random, no I/O: all are arguments | nothing |
| `viz`   | Pure: PCM in, analysis and dot fields out. No I/O, clock or random | std |
| `store` | Disk: library snapshot, cover cache, song cache, settings, session (0600), all atomic writes, versioned | std |
| `desk`  | OS edges: MPRIS over D-Bus (pure Blood wire protocol), macOS now playing + media keys, single instance | objc |
| `core`  | The player without a window: session, library sync, queue, prefetch, plays, workers. Commands in, snapshots and events out | nav, sound, taste, store, desk |
| `mock`  | Test only: a Navidrome stand-in with an invented library, generated audio and faults on demand | http, flac |
| `app`   | View state, messages, views, image pipeline, `main`. Talks to `core` only | core, viz, ui, image |

**Open, and it blocks the release:** `app/keys_linux.c` and `app/board_linux.c` break the rule above. Both must become Blood
(`@export("symbol") pub fn` for the functions the toolkit calls, `dlsym(RTLD_NEXT, ..)` with an `@indirect` extern service for the
library's own ones, XCB calls through `extern service`), with the same tests and the same behaviour, and the `c_sources` lines go.
Lane `port` is doing this since 05:41; the joining lane leaves it alone and picks up the result. `keys_linux.c` is done already: `app/keys_linux.blood`. If one of the two cannot be done in Blood, find another way to the same result
and say why; no C file ships.

## Polish still owed
- Taken since 05:41, leave alone: player faults and seek speed (lane `truth`: `core/`, `app/host.blood`), graphics memory and heap growth (lane `graphics`:
  `app/covers*`).
- Now playing for a song without lyrics leaves the right half empty: the visualiser belongs there, under the title.
- An empty playlist shows a blank dark tile: draw a quiet sign (the note, in the line tone) so it does not look like a cover that failed.
- Visualisers were only judged on made-up music. Watch each with at least three real songs, one of them quiet and acoustic: a quiet
  passage must still show something worth looking at (lift the floor, not the peaks).
- One underrun was seen on a real device with the new quick skips: prove it gone, or make the skip a little slower.

## Threads
UI thread draws and runs `on`, never blocks, never decodes, never touches the network. Workers get jobs by channel and answer by
channel plus a wake. Audio output thread only copies from a lock-free ring: no locks, no allocation, no I/O. Decoder thread fills it.

## Non-FLAC files
`stream?format=raw` for FLAC and WAV. Anything else asks the server for `format=flac` (Navidrome transcodes; no byte ranges, seek
with `timeOffset`). So one decoder path plays the whole library and there is no codec zoo.

## Reliability
A failed request retries with jittered backoff; a song that can't play is marked and skipped, never stops the queue. The server answers
errors with HTTP 200 and an XML/JSON body: anything that is not audio is an error. Queue and position survive a crash (saved locally at
most every 5 s and on change) and sync with `savePlayQueueByIndex`. Plays are kept in an outbox until the server took them.
No password is stored; the session (JWT, Subsonic salt + token) is, with mode 0600. TLS certificates are always verified.
Tokens never appear in logs or error text. An https server may never redirect us to http.
