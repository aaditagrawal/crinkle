# nav

The Navidrome client; any other Subsonic server does for the library, playing, covers, search, playlists and stars. Every call blocks, so none belongs on the UI thread. Any worker may call with its own clone of the
`Session`. Below, **net** stands for `needs { http.Client, std.tasks.Tasks, std.sys.Random } fails { nav.Error }`.

Wire it once, at the top of `main` (one `http.Client` for the whole app: it holds the connections):

```blood
provide { std.sys.Host, std.tasks.PoolTasks, http.DnsLookup,
          http.Client.Reactor(nav.network()), http.Client.DecompressWith(nav.unpacking()) } { .. }
```

The app's package needs the `http` dep line and caps of `nav/package.blood`; the grants are in `workspace.blood`.

## Session
```blood
sign_in(address: str, user: str, password: str) -> Session  net
clean_address(typed: str) -> str  fails { Error }                 // what sign_in does to the address; to show or compare
Session.server(s) -> view str      Session.user(s) -> view str
Session.keys(s) -> Keys            Session.from_keys(move k: Keys) -> Session  needs { Random } fails { Error }
pub struct Keys { pub server: str, pub user: str, pub user_id: str, pub salt: str, pub token: str, pub jwt: str }   // store.Session's fields
```

- No scheme means https. http works only when typed. An http server that redirects to https is followed before the password
  is sent; https to http, or to another host, is `.Downgrade`. The password is used for one request and kept nowhere.
- Two keys: salt + token never age (until the password changes). The `jwt` ages after 48 h without use and is renewed by every
  call that takes `mut s: Session`. Save `keys()` after sign-in and at quit.
- A server without Navidrome's own API is signed in to with `ping` and salt + token; `jwt` stays empty. A key made on the server (`nds_…`), typed in place of the
  password, is asked for with `tokenInfo` and sent as `apiKey` without a name; `salt` stays empty then.
- **Trap:** `.SignedOut` from a call with `mut s` may mean only the old jwt. `load_songs`, `load_albums`, `load_artists` and
  `load_playlists` then fall back to OpenSubsonic by themselves, and `has_play` looks at the song's last play. `songs_newest`, `songs_by_ids`, `songs_rated` and
  `load_plays` can't: music still plays, so don't throw the user out for those. `.SignedOut` from any other call is real.

## What the server can do
```blood
load_offers(s) -> Offers  net                Session.offers(s) -> Offers     Session.set_offers(mut s, o: Offers)
Offers.code(o) -> u32     Offers.of_code(bits: u32) -> Offers                // one number to keep
```

`getOpenSubsonicExtensions`, asked for once a day by `core`. An answer that is no Subsonic server's, like a hotel's page, fails `.Garbled` and changes nothing; 404, 405, 410 and 501 mean an old server. Until then a session counts as Navidrome with what every version of the last years has.

| Extension | With it | Without it |
|---|---|---|
| `formPost` | keys go in the body | GET; POST from 6000 bytes on |
| `songLyrics` | `getLyricsBySongId`, words with their times | `getLyrics` by artist and title |
| `transcodeOffset` | a converted song starts at any second | `open_converted` with a time fails `.Forbidden`: ask `Offers.can_leap()` first |
| `indexBasedQueue` | `savePlayQueueByIndex` | `savePlayQueue`: of a song that stands twice the first counts |
| `playbackReport` | `reportPlayback` | `scrobble` with `submission=false` when a song starts |
| `sonicSimilarity` | `similar_songs` asks `getSonicSimilarTracks` first | `getSimilarSongs` |
| `apiKeyAuthentication` | a key can stand for the password | |

Not used: `transcoding` (the server is told what to send, there is nothing to negotiate) and `topSongsByArtistId` (`top_songs` has the name at hand).

## Songs
`Songs` is a batch and the library alike: `list: Vec<Song>` plus one text that holds every word once.

```blood
Songs.len(s)  id(s,i)  title(s,i)  artist(s,i)  album(s,i)  cover(s,i) -> view str       // free: no allocation
Songs.get(s, t: Text) -> view str                       // any other Text field: s.get(s.list[i].album_id)
Songs.genres(s,i) -> [Text]   moods(s,i) -> [Text]   credits(s,i) -> [Credit]            // Credit { role, id, name }
Songs.find(s, id: str) -> Option<u64>   contains(s, id) -> bool                          // hash lookup, no allocation
Songs.merge(base: Songs, batches: [Songs]) -> Songs  fails { Error }                      // about 5 ms for 3300 songs
Songs.new()   Songs.bytes(s) -> u64
```

- `Song` fields: Text `id title artist artist_id album album_id album_artist album_artist_id sort_title language`; `u32`
  `duration_ms plays sample_rate kbps`; `u16` `track disc year bpm`; `u8` `bits channels rating`; `u64` `size`; `i64` Unix ms, 0 = never,
  `added updated played starred`; `Option<f32>` `track_gain album_gain track_peak album_peak`; `codec`; bools `missing compilation
  explicit has_lyrics`. `Song.is_original()` says raw or converted.
- A `Text` means something only with the `Songs` it came from. Two Texts of one `Songs` are equal exactly when the words are.
- `merge` keeps the indexes of `base`, replaces songs with the same id in place, and adds the rest at the end.
- Edit `s.list[i].starred`, `.plays`, `.rating`, `.played` in place. After removing from `list` yourself, `find` is wrong: `merge` it.
- `Song` is 208 bytes and copies: `s.list[i].year` in loops, not `let x = s.list[i]`.
- `cover(i)` is the album's id, the song's own on compilations. Here 798 pictures cover 3251 songs.

## Reading
```blood
load_songs(mut s) -> Songs  net              load_albums(mut s) -> Vec<Album>  net       load_artists(mut s) -> Vec<Artist>  net
load_playlists(mut s) -> Vec<Playlist>  net  load_genres(s) -> Vec<Genre>  net           load_starred(s) -> Found  net
songs_newest(mut s, by: Newest, from, count) -> (Songs, u64)  net             // Entered Written Starred Played; and how many there are in all
songs_by_ids(mut s, ids: [str]) -> Songs  net      // at most 100
songs_rated(mut s) -> Songs  net     load_plays(mut s, since: i64, most = 1000) -> Vec<Play>  net
album_songs(s, id) -> Songs  net             playlist_songs(s, id) -> Songs  net         // in order; a song twice is there twice
album_shelf(s, shelf: Shelf, count, offset = 0) -> Vec<Album>  net     // Newest Recent Frequent Random Starred HighestRated ByName ByArtist
search(s, query, songs = 50, albums = 20, artists = 20) -> Found  net  // Found { songs, albums, artists }
similar_songs(s, id, count) -> Songs  net    similar_artists_songs(s, artist_id, count) -> Songs  net
top_songs(s, artist_id, artist, count = 20) -> Songs  net
similar_artists(s, id, count = 20) -> Vec<str>  net   // ids, only artists in the library
random_songs(s, count, genre = "", from_year = 0, to_year = 0) -> Songs  net
load_lyrics(s, song, artist = "", title = "") -> Lyrics  net          Lyrics.line_at(l, ms: i64) -> Option<u64>   // Lyrics { timed, language, lines: [Line { at, text }] }
lyric_hits(site: LyricSite, title, artist) -> Vec<LyricHit>   // unsigned, fixed HTTPS host, no session
words_of(hit: LyricHit) -> Lyrics            // inline text or a validated, provider-specific lyric ID
parse_lyric_text(body: str) -> Lyrics        // plain, timed LRC and enhanced LRC with word cues
load_cover(s, id, size, tag = "") -> Cover  net      // Picture { file: WebP, JPEG or PNG bytes, tag }, None, or Same: still the one with this tag
load_queue(s) -> QueueState  net             // { songs, current, position_ms, changed, changed_by }; current is always valid
library_mark(s, old: Mark = Mark {}) -> Option<Mark>  net     // .None: scanning. !new.is(old): something was read. full: everything was read anew
```

- `load_songs` leaves out songs whose file is gone; `playlist_songs` and `songs_newest` by `Written` include them with `missing = true`.
- Keep fresh: `library_mark` differs, then read `songs_newest` by `Entered` and by `Written` as far as they are news; when the count of `Entered` is not what you
  have then, `load_songs` (about half a second). `core/news.blood` does it. A purged song shows only in the count, a file put in with an old date only among `Entered`.
  Stars, ratings and plays don't move `updated`: one row of `Starred` and of `Played` tells whether `load_starred` or more plays are needed.
- A server that is not Navidrome doesn't say when a file was written: `updated` is 0, and `Song.cover` holds the name of its cover, which is no album's id there.
- Covers: without a `Picture.tag` the server can't be asked whether one changed. `None` is also what a picture made up by Navidrome counts as.
- `similar_songs` takes the id of a song, album, artist, playlist or genre. Without Last.fm or a plugin on the server it falls back to the
  same artist and genre, so it is a hint for the radio and not the radio. `top_songs` is empty on this server and slow (0.5 s): never wait on it.
- `Playlist`: `smart` = filled by rules, `fixed` = songs can't be edited (smart or somebody else's).

## Changing
```blood
set_star(s, ids: [str], on: bool, kind: Kind = .Song)  net       set_rating(s, id, stars: u8)  net
send_plays(s, plays: [Play])  net            // Play { song, at }: at = start of the play, Unix ms
has_play(mut s, song, at) -> bool  net       report(s, song, state: Playing, position_ms)  net      // "now playing"; never counts a play
save_queue(s, songs: [str], current, position_ms)  net           // empty clears
create_playlist(s, name, songs: [str]) -> Playlist  net          add_to_playlist(s, playlist, songs: [str])  net
remove_from_playlist(s, playlist, places: [u64])  net            // places in playlist_songs, all as before the call
rename_playlist(s, playlist, name)  net      delete_playlist(s, playlist)  net
fill_playlist(s, playlist, songs: [str])  net                    // these songs in this order, and no others; the name stays
```

- **Trap:** the server counts a play twice when told twice, always answers "ok", and ignores unknown ids. After `.Cut` or `.Timeout` from
  `send_plays`, call `has_play` first. After any `Error.is_unsent()` just send again. The same goes for the playlist calls: look, then repeat.
- Stars, ratings, queue and report repeat themselves safely.

## Streaming
```blood
open_original(s, song, from: u64 = 0, stamp = "") -> Stream  net // Song.is_original: FLAC, WAV
Stream.stamp(st) -> str                                          // the file's ETag, or its date: give it back with `from` to go on another day
open_converted(s, song, from_ms: u64 = 0) -> Stream  net         // all others: FLAC made by the server, whole seconds only
Stream.read(mut st, most = 65536) -> Vec<u8>  net                // empty = the song is complete
Stream.seek(mut st, to: u64)      Stream.position(st)  size(st)  -> u64      can_leap(st) -> bool      duration_ms(st) -> u32      Stream.close(move st)
warm(s)  net                                                      // opens a connection ahead of need
```

- `Stream` is linear: `close` it on every path. One thread reads it. `read` allocates one `Vec` per chunk (the HTTP layer hands it over; nav copies
  nothing), so read on the loader thread, never on the audio thread. It pulls only what you ask for.
- An original reconnects at the same byte (7 tries, about 13 s, then the error; `read` again goes on from `position`). It refuses to continue
  when the file changed on the server (`.Changed`): start over. With a `stamp` that is asked before the first byte (`If-Range`).
- `can_leap`: the server answered with a range, so any part of the file can be asked for.
- A converted song has `size` 0, starts with a new FLAC header, and fails `.Cut` when broken: `open_converted` again at the time played.
- An error page is never handed out as music. A missing file is `.Refused(0)` here (Navidrome says "internal error" for it): skip and mark the song.
- `seek` or `close` in mid-song drops the connection. Call `warm` when a song starts, so the next click finds one open (a new one takes 40 to 110 ms).

## Stopping
```blood
Stop.new()  share(s)  now(s)  is_set(s)  drop(move s)            // linear: every handle, shared ones too, goes to drop
Stop.run<T>(s, work: () -> Result<T, Error>) -> T  needs { Tasks } fails { Error }
let data = stop.run { => try { .Ok(st.read()?) } catch { e => .Err(e) } }?
```

`now` from any thread ends the calls inside `run` at once with `.Stopped`, even in a connect or a read. It costs about 5 us and one more pool thread
while it runs. A stopped `Stop` stays stopped.

## Watching
`watch(s, tell: Change -> ())  net` follows the server's event line until `Stop.now`; it reconnects alone and fails only `.Stopped`, `.SignedOut` or, where the server has no such line, `.NotFound`.
`Change`: `Listening` (check `library_mark` now), `Library`, `Scanning { files }`, `Songs { ids }` (then `songs_by_ids`), `Playlists`. Our own stars are not
echoed. It holds one thread and one connection; `tell` runs on that thread. Scans and plays come within a second, so no polling is needed.
## Errors
`Error` is a small Copy enum with no text, so no address or token can leak: `Offline Timeout Cut Untrusted BadAddress Downgrade SignedOut Forbidden NotFound
Busy { after_ms } Status { code } Refused { code } Garbled Changed TooLarge Stopped`. `after_ms` is the server's `Retry-After`, in seconds or as a date by its own clock.
A TLS connection that drops is `.Cut`, never `.Offline`: whether the request went out can't be told, so a play is not sent twice.
Numbers in answers are kept within 1e15 (counts within 2^31), so they can be added up. A library of more than 2 million songs is `.TooLarge`.
`is_outage()`: later may work, keep it in the outbox. `is_unsent()`: the server has not acted. `is_final()`: never will work, drop it.
Retries inside: 3 tries with 0.1 to 0.4 s of jittered rest, for reads and repeatable changes; the rest only when surely unsent. Silence is not retried: at worst
8 s to connect plus 20 s for the first byte. No more than 4 requests at once.
## What the `http` package can't do
IPv4 only, no proxies from the environment, HTTP/1.1, TLS 1.3 only. It does gzip, ranges and redirects (each decided in `nav`, never to plain http or another
host with a key), and reads the system's certificates.

## Measured
Laptop, release build, server over the internet, medians of 5, against curl on HTTP/1.1 with gzip. nav's times include decoding.

| | nav | curl | | nav |
|---|---|---|---|---|
| all 3251 songs, 4 parallel pages | 464 ms | 488 ms | original, first 256 kB | 80 ms |
| 798 albums | 120 ms | 113 ms | converted from 0:30, first 256 kB | 56 ms |
| 2430 artists | 240 ms | 227 ms | one playlist | 29 ms |

Single runs vary: small calls flip between 25 and 60 ms with curl too, and the library took 0.46 to 0.83 s. A library in memory is 1.4 MB. Decoding 6.4 MB of song JSON takes 24 to 49 ms on one core. The whole check runs in 18 MB of resident memory.
Reproduce: `NAV_SERVER=.. NAV_USER=.. NAV_PASSWORD=.. blood run --release nav.probe.main` (prints counts and times only).

## Navidrome 0.65, worth knowing
- OpenSubsonic errors come inside HTTP 200: code 40 sign-in, 50 not allowed, 70 not found, 0 anything else, a missing file included.
- Smart playlists carry `rules` and are filled when read, so their count can differ from their songs. Unknown ids are ignored when starring.
- Covers: an album id gives one picture for the whole album. `size` resizes on the server and is cached there, so ask for few different sizes.
- Transcodes have no length and no ranges. Too many at once answers 429 with Retry-After: `.Busy`. Prefetch converted songs one at a time.
- `getSonicSimilarTracks` exists only with a sonic plugin, and only then is it among the extensions.
- `updatedAt` of a song is the date of its file, not when the server read it; `createdAt` is when the server first saw it. `lastScan` moves with every scan.
