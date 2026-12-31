# core

The player without a window. The window sends `Command`s and takes `Event`s; neither ever waits. Everything else (network, disk,
decoding, taste) happens on threads inside `Core.serve`.

## Wiring

```blood
let c = core.open(core.Options { places: store.Places.find()?, output: .System { device: "default" } })?   // OpenError.Busy: another copy runs
scope {
    let job = fork { c.serve() }                 // returns after Quit is carried out
    // the window's loop: c.send(..), c.next(), Shell.fd(c.wake_fd())
    c.send(.Quit)
    job.join_ok()
}
c.close()
```

`main` provides, once for the program:
`std.sys.Host, std.tasks.PoolTasks, http.DnsLookup, http.Client.Reactor(nav.network()), http.Client.DecompressWith(nav.unpacking()), sound.Native, store.Native`.
The package that calls it needs the deps lines of `core/package.blood` (caps and `allow_ffi` as there). `core/probe.blood` is a whole small program.

```blood
open(move o: Options) -> Core  needs { Fs, Unix } fails { OpenError }     // reads only settings; no network. About 1 ms
Core.serve(c)                                                             // blocks; one fork, once
Core.send(c, move cmd: Command)                                           // any thread, never waits, order is kept
Core.next(c) -> Option<Event>  needs { Net }                              // one thread, never waits; after a wake take until .None
Core.wake_fd(c) -> i32                                                    // readable while events wait
Core.settings(c) -> view store.Settings                                   // as saved: window size, maximized, page, volume
Core.account(c) -> (str, str)  needs { Fs, Random }                       // saved server and user, for the sign in page
Core.load_cover(c, ask: CoverAsk) -> Option<Vec<u8>>                      // blocks: for a painter thread of yours
Core.writes_finished(c) -> bool                                           // library and disk workers drained during quit
Core.close(move c)                                                        // after serve returned
clock_ms() -> u64  needs { Clock }                                        // the clock of Player.position
```

## Commands (`core/words.blood`)

Songs are rows of `Library.songs`, queue entries are `Entry.key`.
`SignIn SignOut Play Shuffle SetShuffle Radio PlayNext Append Insert Jump Remove Move Batch Undo Toggle Resume Pause Next Previous SeekTo SeekBy Volume Mute Repeat RepeatAll Star StarCollection
NewPlaylist AddToPlaylist RemoveFromPlaylist Covers Search Remember Refresh Sleep Wake Quit
ClearNext RenamePlaylist DeletePlaylist RestorePlaylist MoveInPlaylist RadioPreview LyricEdit SaveAlbum`

- `Play { songs, at, source }`: `source` is any text of yours; it comes back in `Queue` events and after a restart.
- `Insert { songs, to }`: before the entry at place `to`, never before the current song. One step to undo, like every edit.
- Stars and playlist edits the server has not taken within a second go to the disk and are sent by the next run; each happens once. A new
  playlist waits for the first sync of a run, and is told from the ones that were there before it was first sent; those ids are kept with it.
  They wait for their own listener: through a sign out, a session that ends by itself, and somebody else at the same machine.
- `Repeat(bool)`: the current song again and again, without a gap; `Player.repeat` says so. It ends by itself when another song is started by
  hand (Next, a click, Radio) and survives a restart.
- `RepeatAll(bool)` wraps at the end of the queue, skips unavailable rows, suspends automatic picks and respects the sleep timer. Only one repeat mode can be active.
- `Batch { keys, edit }` applies `Up`, `Down`, `Next`, `Last`, `Before` or `Remove` by stable entry keys. For a drop, `Before(0)` means the end. A single undo reverses the edit. The current entry keeps playing.
- `StarCollection` sends the album or artist id and desired state. `Favourites` carries the two sets of ids after a sync, a change or a rejection.
- `NewPlaylist { name, songs }`, `AddToPlaylist { list, songs }`, `RemoveFromPlaylist { list, at, song }`: `list` is `Playlist.id`, `at` and `song` as the
  window shows them. `Event.Playlists` answers each at once with all playlists, and again if the server refuses: then the edit is gone from it.
  Edits of a `fixed` playlist are ignored. A new playlist has a made-up `id` until the server names it; after that `was` holds the made-up one, and
  commands understand both.
- `RenamePlaylist { list, name }`, `DeletePlaylist(list)`, `MoveInPlaylist { list, from, to, song }` are answered the same way. A move is kept as
  "this song before that one" and worked out in the list as the server has it when it goes out, so what somebody else added meanwhile stays; when
  one of the two songs is gone there, nothing moves. `RestorePlaylist { list, name, songs }` takes back a deletion the server has not been told
  of, and otherwise makes a playlist like the deleted one, under a new `id`.
- `ClearNext` leaves the current song alone in the queue and fetches nothing to follow it. One step to undo.
- `Covers([CoverAsk { cover, size }])`: the whole wish list, most urgent first, sent again whenever what is visible changes. What is not in the new
  list and has not begun is forgotten. Four at a time. Each asked-for cover ends as one `Event.Cover`.
- `Search(text)` coalesces consecutive searches. A command between two queries preserves their order. Answers name their queries.
- `RadioPreview { id, ticket }` asks for album or artist radio without changing the queue. The UI checks the ticket before showing the result.
- `LyricEdit { song, edit }` supports Search, Select, Cancel, Shift and Reset. Searches and selections have request IDs.
- `SaveAlbum { id, keep }` updates the offline set. Saving again retries missing tracks.
- `Kin { artist, name }`: the best known songs of an artist (rows) and artists like that one (ids) come as `Event.Kin`. No event when the
  server can't be asked. It may take seconds and holds up nothing else. `Library.genres` and `Album.added` need no question.
- `Remember(Look { width, height, maximized, page, scale, theme, lyric_sources, ending, spatial })` saves the settings, also at quit. Changing sources cancels outstanding online work and clears those results.
  `spatial` updates the local deck immediately. It stays with this player across device handovers and group playback.
- `RetryLyrics(song)` checks Navidrome again for the current song. When empty, it can start an online lookup even while paused.
- `Rate { song, stars }`: 1 to 5, 0 for none. Kept over an outage and a restart like a star, and taken back when the server refuses.
- `Doze(minutes)`: the sleep timer, 0 for none, `TO_SONG_END` for the end of the song. It fades for 8 s, pauses, and is in every `Player` as `doze` and `doze_until_ms`.
- Media keys and sleep: `command_of(e: desk.Event) -> Option<Command>` (`core/desk.blood`); `.None` for `Raise` and `Quit`, which are the window's.
  `now_playing(l: Library, p: Player, now_ms, shuffled, art = "") -> desk.NowPlaying` fills what `Desk.publish` takes.

## Events (`core/events.blood`)

| Event | When |
|---|---|
| `Library(Library)` | From the disk at once, and after a sync that changed something. A first start asks for songs and playlists together; if the playlists are late the songs come first, without them. |
| `Music { obeyed, now: Player }` | Something in the player bar would look different. Not for a clock that agrees with `Player.position(clock_ms())`. |
| `Queue { obeyed, list, at, source, shuffled }` | The list, the place or the source changed. |
| `Star { song, on }`, `Rate { song, stars }`, `Marked { song, fault }`, `Plays { song, plays, at }` | One song changed. `Star` also takes back a star the server refused. |
| `Playlists(list)` | All playlists by name, after an edit of ours. Takes the place of `Library.playlists`; rows move. |
| `Unsaved { queue, settings }` | `Can't save changes`: the disk refuses the queue (beside Up next) or the settings (beside the volume). All false when it is over. |
| `Lyrics { song, lyrics }` | `pending` while checking sites. `source` is zero for Navidrome or the matching site's single bit. `checked` is the active mask for online requests. `failed` distinguishes an unavailable source from a completed search with no match. |
| `RadioPreview { ticket, songs, failed }` | The rows in the returned radio selection. |
| `LyricResults(results)` | The current song and request, ordered matches and selection or failure status. |
| `Offline { albums, ready, failed }` | Chosen albums, ready song rows and any failure to save the choice. |
| `OfflineSong { album, song }`, `OfflineDone { full }` | One track became available or the worker finished this pass. A full cache needs space before a retry. |
| `Peaks { song, peaks }` | 512 bytes for the current song, initially what was heard and later the whole song. |
| `Found { query, found }`, `Cover { ask, file }` | Answers. `file` is `.None` when there is none or the server is away: ask again after `Trouble(.None)`. |
| `Here(Option<Vec<u32>>)` | Without the server: the songs that are on the disk. `.None` when all can play again. |
| `Repainted(cover)` | The server has another picture than the one shown before. Ask for it again; until then keep the old one. |
| `Door { door, fault }` | `Opening`, `Shut` (show sign in), `Knocking`, `Open`. |
| `Trouble(t)` | The one connection line of COPY.md, `.None` when it is over. |
| `Obeyed(n)` | So many commands are carried out, and all that came of them was told before this. |
| `Over` | All is written; `serve` returns now. |

`obeyed` counts the commands carried out when the event was made (`Covers` does not count, it takes a way of its own). A window that shows a click at
once ignores `Music` and `Queue` with fewer than it sent.

## Library (`core/library.blood`)

`songs`, `order` (songs that are there, by title), `albums` (by title; songs by disc and track), `artists` (by name; newest album first), `playlists`, `rings`
(`Starred Played New Unplayed` as in COPY.md), `recent` and `newest` (albums, at most 60), `joined` (songs there by the day they were added, oldest first, albums together) and `heard` (songs by last play, latest first, at most 512). Rows of songs and covers keep their meaning while the
program runs, new ones come at the end; rows of albums, artists and playlists are new with each library: keep their `id`. A song that left the server keeps
its row with `gone: true` and is in no list but playlists and the queue. Cover 0 is none.

## What it promises (`Mind.fault` in `sim_tests.blood` checks it after every step of the tests)

One current entry at most, and what sounds is that entry. The queue never loses or doubles an entry; keys are never used again. An answer for an older
command never wins over a newer one. A song that fails is marked and passed over; ten failures in a row stop the music and
take those marks back, and so does the end of an outage. A play counts once, at half the song or 4 minutes of real listening, and is on the disk before it is sent. Losing the output pauses. Quit ends within 1.5 s: it waits for the disk, and for the
server only that long.

A song is given up only for a fault of its own. When a request fails, the server is asked something harmless too: if that fails as well (a page of a
proxy, 5xx, a redirect, a refusal of everything), it is the server, so nothing is marked, no play or star is thrown away, `Trouble` says so and the
music waits and goes on by itself. Not there or not allowed marks at once, unreadable bytes after three tries, no answer at all after eight (about 20 s).
Bytes that can't be decoded are thrown away and fetched once more before the song is marked. The place is never written for a list that is not on the disk yet.

A song from the server is given to the engine 12 s ahead before the rest of the file goes to the disk first. A cover inside the file is not
counted as music, however small the pieces are in which it comes (`Front`), and the engine comes first again as soon as it has less than
a second left unread (`sound.Feed.unread`). On a slow line the cover is jumped over: `Pace` weighs what is left of it at the speed so far
against twice the wait for the first answer, and the hole is filled once the engine has its 12 s. Not for a song under half a minute, a
line less than twice as fast as the music, or a server that ignores ranges (`nav.Stream.can_leap`).

Without a network the library, covers, search and every song that is wholly on the disk go on as before, and the queue passes over the others while one
that is here follows. When none does, the next one waits, with `Trouble(.Offline)`. After a seek or a change of song the place may be corrected once by less than 0.1 s when the sound itself begins.

Times on the test machine (release build, 3251 songs, server 0.3 to 0.5 s away): library from the disk 3 to 18 ms after the start; on a first
start the songs 0.5 to 0.75 s after `SignIn`, with the playlists in the same moment or 0.1 s later; click to sound 1 to 27 ms from the disk, 0.2 to 0.8 s from the server; seek on the disk 25 to 31 ms
as the engine tells it, 80 ms from the key to the ear with 20 to 25 ms of measuring in it. Next, with the bytes here, 1 to 35 ms,
also at another sample rate: the engine opens the output at the new rate beside the one that still fades.

## How it is built

`mind.blood` decides and does nothing else: no clock, disk, network or thread. `player.blood` runs it on one thread and hands its `Work` to the others:
`shelf.blood` (sign in, sync, watching), `news.blood` (what changed in the library), `keep.blood` (answers on the disk), `hands.blood` (disk, reports, stars, plays, lyrics, covers, waveforms), `feed.blood` (song bytes), `ear.blood` (engine),
`think.blood` (taste). `sim_tests.blood` is a server, disk and engine made of simulated time for the tests of `mind`.

`soak.blood` runs all of it against `mock` with a random listener and random faults and keeps books of its own of queue, plays, stars and places; `trial.blood`
asks one question at a time, those of `docs/ACCEPTANCE.md` and of the caches (`kept`, `painted`, `moves` with `MOCK_FLAGS="--late 5"`, `down`: the server's process ends, `page`; and with `--other 1000`, of converted songs, `short`, `longer`, and `middle` with `MOCK_LIBRARY="--songs 400"`, also `--plain`); `ledger.sh`
counts requests, bytes and milliseconds of a start, a scroll and an album, the first and the second time; `soak.sh` runs many side by side. Build with `blood build --release core.soak.main -o SOAK` (the entry in
`package.blood` has to name it) and `mock.main`, then `SOAK=… MOCK=… core/soak.sh OUT a:cut+slow+html:1 b:@plays:7`. `SOAK_LIVES=5` kills it with -9 that often first.
`accounts_probe.blood` asks who gets what when sessions end and listeners change, on two mocks. `SOAK_URL` is a mock's: never point it at a real server, it plays, stars and signs in for real.

`Player.format` is the original file: `codec.name()` is `FLAC`, `WAV`, `MP3`, `AAC`, `VORBIS`, `OPUS` or empty; `bits` is 0 for the lossy ones, whose
line is the name alone.
