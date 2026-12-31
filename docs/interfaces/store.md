# store

Everything Crinkle keeps on disk. `needs { std.sys.Fs }` on every call that touches a file; `fails` is always
`std.sys.IoError` unless a line says otherwise. A missing, damaged or other-version file reads as absent, never as a
crash. Provide `std.sys.Host` in the app, `std.sys.MemFs` in tests; `store.Native` where a call `needs { store.Disk }`. What each cache is for and how long
its content is good stands in `docs/ARCHITECTURE.md`.

## Start, accounts

```blood
pub struct Places { pub config: str, pub state: str, pub cache: str }     // build one by hand in tests
Places.find() -> Places  needs { std.sys.Env } fails { NoHome }           // XDG, or ~/Library on macOS
Lock.take(p: Places) -> Option<Lock>  fails                               // .None: another Crinkle runs
Lock.home(l: Lock) -> Home                                                // clone it into workers
Lock.release(move l: Lock)                                                // last, after every writer stopped
Home.account(h: Home, server: str, user: str) -> Account  fails           // spell server the same way every time
Account.erase(move a: Account)  fails                                     // everything of this account; close its files first
Account.sign_out(move a: Account)                                         // all but the plays, stars and edits the server has not taken
Account.is_there(a) -> bool                                               // false: somebody emptied the cache folder. Open everything anew
Account.folder(a) -> str                                                  // of the caches, for Disk.room
Home.sweep_accounts(h: Home, mine: Account, now_ms: i64)                  // caches of others that nobody opened for 90 days
```

`Lock` is linear; the system drops it however the process dies. `Home` and `Account` are plain values.

## Session and settings

```blood
pub struct Session { pub server: str, pub user: str, pub user_id: str = "", pub jwt: str, pub salt: str, pub token: str }
Home.save_session(h, s: Session)  fails        Home.load_session(h) -> Option<Session>        Home.forget_session(h)  fails
pub struct Settings { pub volume: f32 = 1.0, pub muted = false, pub width: u32 = 1280, pub height: u32 = 800,
    pub maximized = false, pub page: str = "", pub scale: u32 = 0, pub theme: str = "", pub song_bytes: u64 = 4 GiB,
    pub ending: Ending = .Personal, pub lyric_sources: u32 = 3,   // 1 LRCLIB, 2 NetEase, 4 SimpMusic, 8 Genius. Zero keeps all requests on the music server.
    pub devices_for: str = "", pub spatial: u32 = 0 }
Home.save_settings(h, s: Settings)  fails      Home.load_settings(h) -> Settings              // defaults when absent
```

Session: mode 0600, no password field, no `Show`, so it can't be interpolated into a log line.

Spatial stereo follows the optional `devices_for` string. Values 0 through 3 mean Off, Auto, Speakers and
Headphones in that order. The player treats a missing or unknown value as Off. Saving Off keeps the older
layout. An enabled choice with no Devices account writes an empty string before the number.

## Per-account choices

`Account.save_correction(song, Correction { source, id, offset_ms })` stores the provider bit, opaque record ID and
timing shift with a limit of one minute either way. `load_correction(song)` returns the default when missing or
damaged. No external lyric text or search query is stored.

`Account.save_offline(albums)` replaces the album ID list atomically. `load_offline()` restores it. The catalog supplies
the songs for each album. The song cache tracks completed audio and partially downloaded files.

## Queue

`automatic` counts the trailing recommendations. Older queues default to zero so switching to Stop preserves user choices.

```blood
pub struct Queue { pub songs: Vec<str> = [], pub index: u32 = 0, pub position_ms: u64 = 0, pub source: str = "", pub shuffled = false, pub repeat = false, pub repeat_all = false, pub automatic: u32 = 0 }
QueueFile.open(a: Account) -> QueueFile  fails           // linear
QueueFile.load(mut q) -> Option<Queue>
QueueFile.save(mut q, queue: Queue)  fails               // flushes; when the list changes
QueueFile.save_place(mut q, index: u32, position_ms: u64)  fails    // no flush, no allocation; every second is fine
QueueFile.close(move q: QueueFile)
```

`save_place` is for the list last saved or loaded. It survives a killed app at once, a power cut after about 30 s.

## Plays not sent yet

```blood
pub struct Play { pub song: str, pub played_ms: i64, pub tried: bool = false }
Outbox.open(a: Account) -> Outbox  fails                 // nothing to close
Outbox.add(mut o, song: str, played_ms: i64) -> bool  fails      // on disk when it returns. false: known already, or no id
Outbox.trying(mut o, song: str, played_ms: i64)  fails   // before the request
Outbox.done(mut o, song: str, played_ms: i64)  fails     // after the server took it
Outbox.waiting(o) -> [Play]                              // oldest first
```

A play is named by song and start time. The last 256 finished ones are remembered, so adding one again does nothing.
**Trap:** a play with `tried == true` may have reached the server although the answer got lost, and the store can't know.
Ask for the song's last play time first; if it is `played_ms` or later, call `done` without sending.

Queue files that predate repeat all open with it off. The optional flag follows the automatic count.

## Stars and playlist edits not sent yet

`Account.favourites()` reads the last cached album and artist ids for one listener. `Promises.collections` keeps outstanding changes by kind and id, independently of the cache. The optional trailing section is absent in older files.

`load_promises(a: Account) -> Promises` (none when missing or damaged) and `save_promises(a, p)  fails`: `stars: [(song, on)]` and `edits: [Edit]`, oldest
first, in one small file written whole. `Edit.sent` with `before` says that it may have arrived, and what the playlist held before it.

## Library

```blood
pub struct Library { pub stamp: str, pub saved_ms: i64, pub songs: Songs, pub albums: Albums, pub artists: Artists, pub playlists: Playlists }
Account.save_library(a, l: Library)  fails               Account.load_library(a) -> Option<Library>
T.len(t) -> u64     T.push(mut t, row: TRow)     T.row(t, i: u64) -> TRow from { t }     // T: Songs, Albums, Artists, Playlists
Playlists.push(mut t, row: PlaylistRow, songs: [u32])    Playlists.songs(t, i: u64) -> [u32]
Texts.len(t) -> u64    Texts.push(mut t, s: str)    Texts.at(t, i: u64) -> view str
```

Each row field is a public column of the table too: `Texts`, or a `Vec`. Loop over columns (`l.songs.year[i]`,
`l.songs.title.at(i)`); `row(i)` is for one song. Row fields all have defaults.

| Table | text | u32 | i64 | other |
|---|---|---|---|---|
| Song | id title sort_title artist artist_id album album_id album_artist album_artist_id genre suffix cover | track disc year duration_ms bit_rate sample_rate bit_depth channels plays rating flags | added_ms played_ms starred_ms updated_ms | u64 size; f32 track_gain track_peak album_gain album_peak |
| Album | id name sort_name artist artist_id genre cover | year songs duration_ms plays rating flags | added_ms played_ms starred_ms | |
| Artist | id name sort_name cover | albums songs plays rating flags | played_ms starred_ms | |
| Playlist | id name owner cover | duration_ms flags | changed_ms | songs: rows of `Songs` |

Flags: `STARRED MISSING COMPILATION EXPLICIT SMART PUBLIC`. No gain known is `NO_GAIN` (a NaN: test with `x.is_nan()`, not
`==`). A playlist entry whose song is not in the table is `NO_SONG`. Columns of uneven length fail the save as `Invalid`.
Playlist songs are row numbers: after removing or sorting songs, renumber them.

## Covers and waveform peaks

```blood
Pack.open(a: Account, name: str, limit: u64) -> Pack  fails       // linear. ("covers", COVER_BYTES), ("peaks", PEAK_BYTES)
Pack.put(mut p, key: str, value: [u8]) -> bool  fails             // false: empty, or over limit/8
Pack.get(mut p, key: str, mut out: std.bytes.Bytes) -> bool       // replaces out; allocates nothing once out is big enough
Pack.has(p, key: str) -> bool     Pack.len(p) -> u64     Pack.save(mut p)  fails     Pack.close(move p: Pack)
```

Key a cover by id and size (`"$id@$px"`), with whatever changes when the picture does; peaks by song id and file version.
It is one ring file that never passes `limit`; what is read from its older half is written again, so used covers stay.
Opening with a smaller limit than the file has starts empty. A bad checksum is a miss.

```blood
pub struct Picture { pub tag: str, pub checked_ms: i64, pub stamp: i64, pub file: Vec<u8> }     // no file: the server has none
Pack.put_picture(mut p, key, v: Picture) -> bool  fails      Pack.get_picture(mut p, key) -> Option<Picture>
Pack.keep(mut p, key, answer: [u8], now_ms: i64)  fails      Pack.recall(mut p, key, now_ms: i64) -> Option<(Vec<u8>, i64)>   // and its age in ms
age_ms(then_ms, now_ms) -> i64                               // LONG_AGO when the clock was turned back or it is unknown
```

A pack says how old something is, never whether that is too old. A plain image that 0.1.0 kept under `"$id@$px@$stamp"` is no `Picture`: `get` still reads it.

## Room on the disk

```blood
Disk.room(dir: str) -> Option<Room>  needs { store.Disk }     // Room { free, whole } in bytes; .None: the system won't say
song_budget(room: Option<Room>, held: u64) -> u64             // a quarter of what is free beyond a spare, 32 GiB at most, 512 MiB while 2 GiB are free, 4 GiB when unknown
is_tight(room: Option<Room>) -> bool                          // under 64 MiB: keep nothing more that can be had again
```

Ask before every song: about 2 us. With `set_limit` and `start` or `trim` the songs shrink when something else fills the disk.

## Song files

```blood
SongCache.open(a: Account, limit: u64) -> SongCache  fails                // nothing to close
SongCache.reserve(mut c, move keys: Set<str>)                            // replace the songs protected by offline albums
SongCache.pin(mut c, keys: [str])                                         // playing and next; replaces the pins before
SongCache.has(c, key, tag: str) -> bool     SongCache.bytes(c) -> u64
SongCache.open_song(mut c, key, tag: str, now_ms: i64) -> Option<SongFile>
SongCache.start(mut c, key, tag: str, total: u64, now_ms: i64, ahead = false, guess: u64 = 0) -> Download   fails { std.sys.IoError, Refused }
SongCache.finish(mut c, move d: Download, now_ms: i64) -> bool            // whole? keeps the part if not
SongCache.set_limit(mut c, limit: u64)   SongCache.trim(mut c)   SongCache.discard(mut c, key: str)
SongCache.line_up(mut c, keys: [str])                                     // the queue after the pinned ones, nearest first
SongCache.favour(mut c, liked: (str) -> i64)                              // ms by which each song counts as played later
SongCache.whole(c) -> Vec<(str, str)>                                     // key and tag of what can be played without a server
pub enum Refused { Whole, Busy, Full }     pub struct Range { pub from: u64, pub to: u64 }    // to is not included

Download.gap(d, at: u64) -> Option<Range>              // what to ask the server for next
Download.write_at(mut d, at: u64, bytes: [u8])  fails  // flushes every 8 MB
Download.ready(d, at: u64) -> u64                      // bytes readable from at without a gap
Download.reader(d) -> SongFile  fails                  // play while it arrives
Download.have(d) -> [Range]    Download.save(mut d)  fails    Download.set_total(mut d, total: u64)  fails
Download.stamp(d) -> str       Download.set_stamp(mut d, stamp: str)      // the server's ETag, for If-Range when the rest is fetched another day
Download.takes(d, end: u64) -> bool                    // may bytes up to there still be written?    Download.shut(mut d): no more
Download.close(move d: Download)                       // only when quitting; otherwise finish
SongFile.len(f) -> u64  fails    SongFile.read_at(f, at: u64, len: u64, mut into: Bytes) -> u64  fails    SongFile.close(move f)
```

- `tag` names the file's version (size and change time from the server). Another tag drops what is here.
- Order: `open`, `pin` the playing and next songs, then `start` or `trim`. `open` itself evicts nothing.
- What goes first: the least of last use + `favour` + a place in the queue (30 days, 6 hours less for each place). A last use in the future counts as now.
- `start(.., ahead = true)` is for songs nobody waits for: `Refused.Full` rather than pushing out one that comes sooner in the queue. Then stop fetching ahead.
- `total == 0` is a stream of unknown length: never resumed, whole only after `set_total`, which fails when bytes are missing. Say with `guess` about how long it will be: without room for that it is `Full`, and past the room there is `write_at` fails.
- `Refused.Full`: pinned and open songs fill the limit. Play the song without keeping it.
- `reader` past `ready` reads zeros or nothing. `read_at` appends to `into`; clear it yourself. A disk error in `write_at` ends the caching, not the song: call `finish` and go on from the network.
- Resume with a ranged request. If the server answers 200 instead of 206, write from 0, not from the gap.

## Threads

Each of `QueueFile`, `Outbox`, `Pack` and `SongCache` has one owner at a time: keep them on one disk worker, or put one in
`Shared.new_mutex` and end it with `Shared.release_mutex_with(move s) { move p => store.Pack.close(move p) }`.
`Download` and `SongFile` need no cache and no lock: hand them to a network or decoder task through a `Channel` (end that
with `Channel.close_drain(move ch) { move d => store.Download.close(move d) }`). An evicted song stays readable through an
open `SongFile`. Nothing here belongs on the UI or audio thread.

At quit: stop workers, `finish` downloads, `save_place`, close queue and packs, `Lock.release`.

## Costs

Release build, btrfs on NVMe, machine under load 14 to 18 from other work. "Cold" means the file was dropped from the page cache.

| What | Time |
|---|---|
| Library of 3400: load, cold, save | 0.7 to 1 ms (worst 7), 5 ms (worst 6), 12 to 50 ms |
| Library of 100000 (45.7 MB): load, cold, save | 46 to 77 ms (worst 143), 71 to 77 ms (worst 102), 100 to 260 ms |
| Queue of 3400: save, load, `save_place` | 16 to 26 ms, 0.1 ms, 1 us |
| `Outbox.add` | 7 to 10 ms (a flush) |
| 1000 covers of 7 / 25 / 73 KB: put | 4 / 16 / 26 ms |
| the same, get | 2 / 11 / 13 ms |
| `SongCache.open` with 41 songs, `open_song`, 64 KB read | 0.6 ms, 7 to 11 us, 6 to 10 us |
| `SongCache.open` with 8000 songs, notes in the page cache | 45 to 48 ms |
| Small song `start` + `finish`, 100 MB written | 20 to 31 ms, 580 to 870 ms |
