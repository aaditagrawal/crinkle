# mock

A stand-in for Navidrome 0.65 on `127.0.0.1` over plain http. Test only: no other package depends on it. The
library, the sound and the covers are invented and are the same for the same `--seed` and `--songs`.

## Run

```
cd mock && blood build --release -o /tmp/mock
/tmp/mock                       # 3,400 songs on port 4590, user demo, password demo
/tmp/mock --songs 100000 --port 4591
```

It prints one line on stderr when it is ready, and takes connections from then on. Stop it with a signal; it
stores nothing but the encoded sound (500 MB in `~/.cache/crinkle-mock`, about 1.3 s to make on eight cores,
reused by every later start). `--help` lists every flag.

| Flag | |
| --- | --- |
| `--songs N` `--seed N` | size and variant of the library |
| `--short` | only songs of 1 to 24 seconds, all FLAC unless `--other` is given (MP3 then) |
| `--other N` `--gone N` | songs in a thousand that are WAV or MP3 (40), and that are missing on disk (0) |
| `--late N` | the last N songs are not there until `library?do=add` |
| `--user` `--password` `--admin` | the one account; not an admin by default |
| `--key WORD` | an API key that signs in alone, as `apiKey` |
| `--plain` | a Subsonic server of 2015: no API of its own, nothing of OpenSubsonic, an empty search finds nothing, forms in a body go unread, no `ETag` on covers |
| `--base /music` | live under a sub-path |
| `--logins N` | sign-ins allowed in 20 s, and wrong passwords on `/rest` (5, as the real one; 0 for no limit) |
| `--latency MS` `--jitter MS` `--bandwidth BYTES` | a slow line for everything |
| `--fault SPEC` | a fault from the start, may repeat |
| `--now MS` | the library's clock; default noon on 25 December 2026 UTC |
| `--cache DIR` `--no-gzip` `--port N` | |

The clock starts at `--now` on every start and runs at normal speed, so "newest" and "played last" repeat.
Changes by clients (stars, playlists, queue, plays) live until it stops. Sign-in tokens stay good over a restart.

## What is in the library

- FLAC 16/44.1, 16/48, 24/48, 24/96, 24/192 and mono; some WAV; some MP3, which is real MP3 but silent. Every
  FLAC has its own tags, some a picture inside, some a seek table, some ReplayGain (album only). Lengths differ per song.
- Names in nine kinds of script, joined guests (`A • B`), albums with two discs, compilations, albums with no
  picture, artists with one song, an empty playlist, one of 1,200 songs and a smart one that can't be edited.
- 8% of songs have timed lyrics and 4% plain ones, all `Line 1`, `Line 2`, ...
- **The first album** (`firstAlbum` in `/_mock/info`) is for playback tests: tracks 1 to 4 are one piece cut in four
  that must join without a gap, track 5 lasts one second, track 6 is 24/192. Track 1 has timed lyrics, 2 plain ones.
- Covers are PNG or JPEG, up to 600 pixels.

Many songs share one encoded programme and stop early at a frame border. Those have no MD5 in their FLAC header;
the first album's tracks have a true one.

## Faults

On the command line `--fault kind=stall,path=/rest/stream,at=100000,ms=5000,times=1`; while running the same words
as a query: `curl '127.0.0.1:4590/_mock/fault?kind=stall&path=/rest/stream&at=100000&ms=5000&times=1'`.

| `kind` | Effect |
| --- | --- |
| `latency` | `ms` before the answer, plus up to `n` at random |
| `slow` | the headers come one byte every `ms` |
| `bandwidth` | `n` bytes a second |
| `stall` | the body stops at byte `at` for `ms`, then goes on |
| `cut` | the connection closes at byte `at` of a body that promised more |
| `truncate` | the body ends at `at` and the headers agree; `at=0` is an empty file |
| `length` | `Content-Length` is `n` too large or `at` too small; a converted stream gets a guessed length |
| `corrupt` | `n` bytes from `at` on are wrong |
| `refuse` | the connection closes without an answer |
| `status` | status `n`, with `Retry-After` when `ms` is set, as a date with `to=date` |
| `error` | status 200 with Subsonic error `n` |
| `expired` | 401, once per `times` |
| `redirect` | 302 to `to` |
| `html` | status 200 and a web page |
| `gone` | the song is listed but not on the disk: status 200 with an error, as the real one answers |
| `field` | the JSON field `to` is left out; `n` 1 is null, 2 an empty text, 3 another type, 4 and 5 a number a tenth too small or too large |

All take `path` (any part of the path and query; empty is every request), `after` (let so many pass), `times`
(strike so often, 0 for always) and `pct` (strike so many in a hundred). Several can apply to one answer. Byte
positions count from the start of the answer, not of the file. Queries are matched decoded, without credentials.

## Control

All under `/_mock/`, no sign-in, never touched by faults and never logged.

| | |
| --- | --- |
| `fault?...` `faults` `clear` | add one, list them with their hits, remove all |
| `expire` | ends every session; the next `/api` call gets 401 and signing in works |
| `library?do=...&at=I&n=N` | changes N songs from the I-th on, and a scan ends: `add` (the `--late` ones), `lose` the file, `purge` the song, `tag` (another title), `file` (another sound and size), `cover` (of albums), `scan` (nothing). `old=1`: the files say they are as old as before, as after a copy that keeps dates. `full=1`: the scan was a full one |
| `reset` | everything clients changed and all faults back to the start; sessions go on |
| `log` (`?clear=1`) | the last 1,000 to 2,000 requests: `at` ms, method, target without credentials, range, code, body bytes, `us` taken |
| `stats` | `requests`, `bytes`, `failedLogins` |
| `info` | sizes, seed, clock, `firstAlbum`, `firstSong` |

## Behaviour copied on purpose

- `/rest` errors come with status 200. XML is the default; `f=json` and `f=jsonp` work. Both are written by one function.
- `/api` answers carry a renewed token in `x-nd-authorization`; `_end` at or below `_start` means no limit.
- `stream` with the file's own format sends the whole file and **ignores `timeOffset`**. `timeOffset` works only
  when the song is converted, and a converted stream is chunked, has no length and no ranges.
- A song missing on disk is a 200 with an error body, not a 404.
- `updatedAt` is how old the file says it is, `createdAt` when the server first saw it. Every scan moves `lastScan`, also one that finds nothing.
- Covers carry an `ETag` and answer `If-None-Match` with 304; the placeholder of an album without one is `no-store`. Songs answer `If-Range`.
- After five wrong passwords in 20 s the right one fails too on `/rest`; the sixth `/auth/login` in 20 s is a 429.

## Not like the real one

- The only conversion is to FLAC. Any other `format` is answered with FLAC.
- `cut` ends the connection in good order (FIN); there is no reset.
- `/missing`, shares and tags other than `genre` are empty lists. Podcasts, jukebox and user editing are 501, as there.
- No `/api/events`, https, Opus, AAC, 32-bit, more than two channels, or an ID3 block before FLAC.
- 60 connections at once. An idle one holds its place, so the 61st waits.
- It is much faster than a real server. For a fair picture of a home network add `--latency 20 --jitter 20`.

## For Feishin

Add a server of type Navidrome with `http://127.0.0.1:4590`, demo, demo, and leave the player on Web. Page
size, ids and order are the same in every run, so timings compare.
