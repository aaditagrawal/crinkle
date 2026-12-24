# taste

What to play, in which order, and search. Pure: no I/O, no clock, no global random. Time and seeds are arguments, no
capability is needed and nothing `fails`. Songs, artists, albums and labels are `u32` indexes into one `Library`;
`NONE` (0xFFFFFFFF) means nobody. Server ids are only looked at while building. From another package write every name in full: `taste.World.new(..)`,
`taste.NONE`, `taste.Row { .., ..taste.Row.of(title) }`.

## Library: from server rows to indexes

```blood
let b = Builder.new()
let song = b.song(Row { album_key: id, album: name, album_artist: aa, language: "hin", compilation: false, year: 2001,
    seconds: 214, added_at: ms, disc: 1, track: 3, ..Row.of(title) })      // u32, 0, 1, 2 ... in the order of the calls
b.artist(key, name)     // everyone in the artist role, the lead first, then remixers
b.credit(key, name)     // composer, lyricist, arranger, producer, conductor
b.genre(word)           // the most telling first
b.mood(word)
let lib = Builder.finish(move b)
```

`Library`: `len()`, `people()`, `albums()`, `title(song)`, `person(p)`, `album_name(a)`, `label(l)`, `is_mood(l)`,
`genre(word) -> Option<u32>`, `mood(word) -> Option<u32>`, `genres_of(song)`, `moods_of(song)`.
Columns by song: `album`, `year`, `seconds`, `added_at`, `place`, `kind` (language), `apart` (bits `SPOKEN COMEDY HOLIDAY TOY`).
Lists, `Packed` (`row(i) -> [u32]`, `size(i)`, `rows()`, `first(i)`): `artists`, `credits`, `labels` by song; `by_artist`,
`by_credit`, `by_album` (disc and track order), `by_label`, `by_kind` the other way round.
Server ids: `person_keys`, `album_keys` with `find(key) -> Option<u32>` and `get(i) -> view str`; words of languages: `kind_words`.

## World: the library and the listener

```blood
let w = World.new(move lib, Now { ms, offset })           // offset: local time zone in ms. w.lib is the library from now on
w.think(Heard { plays, last_at, starred, log, lists }, now)
w.spend(songs, now_ms)        // these were dealt: the next shuffle brings others
w.bar(song, true)             // can't play (missing, offline): never brought
w.ring(.Loved) -> [u32]       // .Loved .Known .New .Never        w.ring_of(song) -> Ring
merge_log(own: [Moment], server: [Play]) -> Vec<Moment>   // one log, a play known to both counts once
```

`Heard`: `plays: Vec<u32>`, `last_at: Vec<i64>`, `starred: Vec<u8>` run along the songs, short or empty is fine.
`log: Vec<Moment>`, oldest first: `Moment { song, at, what: .Play | .Away | .Closer, how: .Tap | .Shuffle | .Mix | .Autoplay | .Server,
heard: 0..1 }`; heard below 0.25 is a skip and counts against the song. `lists: Vec<Playlist>`: `Playlist { songs, trust }`, trust 1
by hand, 0.3 by a script, 0 smart.

## Shuffle, mix, radio, this hour

```blood
w.shuffle(source, Deal { count: 40, seed, wander: 0.3, from: NONE, open: NONE }, behind: [u32]) -> Vec<u32>
w.mix(song, similar: Vec<u32>, count, seed) -> Vec<u32>          // the song itself first
w.radio(Session { queue, skipped, similar }, count, seed) -> Vec<u32>
w.usual(now, count) -> Vec<u32>                                  // empty when nothing ever played around this hour
```

`Source`: `.Everything .Ring(r) .Label(l) .Language(k)` choose; `.Artist(p) .Album(a) .Songs(vec)` play the list whole.
- Choosing: shelves come in shares set by `wander` (0 stays with what is loved, 1 goes far out); recently dealt or heard, thrown
  away, jingles, talk, jokes and carols out of season wait to the end. `behind` (heard or queued, oldest first) isn't repeated.
- Whole: every song exactly once, recents in the second half. A playlist is `.Songs(its songs)`; a song listed twice comes twice.
- `count: ALL` gives the full order; a smaller count is exactly its beginning.
- `from` is the song that plays and that the first one follows on. `open` is a song to put first ("shuffle, starting with this one").
- `similar`: indexes of the server's similar songs for the last song, best first. Pass `[]` when there is no answer: don't wait for
  the network. Answers from fewer than three other artists are ignored, since plain Navidrome names the artist's own songs.
- Same world, same arguments, same seed: same answer. Take a fresh seed for each press.

## Queue

A plain value without audio. After a change compare `current_key()` with the one before: if it differs, start `current()`.

```blood
Queue.new()   Queue.restore(songs, at)   q.current() -> u32 or NONE   q.current_key() -> u32, 0 for none
q.ahead() -> [u32]   q.behind() -> [u32], the one that plays included   q.len()   q.songs   q.keys   q.at   q.asked
q.play_now(songs, at, position_ms)      // new queue; position_ms is how far the old song was, for undo
q.play_next(songs)   q.add(songs)       // right behind the one that plays; behind all that was asked for by hand
q.move_to(from, to)  q.remove(from, count, position_ms)  q.clear_ahead()  q.replace_ahead(songs)
q.next() -> bool     q.back() -> bool   q.jump(place) -> bool   q.place_of(key) -> Option<u64>
q.extend(songs)                         // the radio lengthening it; not something to undo
q.can_undo()  q.undo() -> Undone        // .Nothing, .Same (music goes on), .Changed { position } (play current from there)
```

Lists on screen use `q.keys[i]` as the row's identity: the same song may be in a queue twice, and keys stay when rows move.
50 changes can be undone. Undo never stops what plays unless the change itself had started it.

## Search

```blood
let s = Search.new(w.lib)       // again after each new library
s.set_lists(names: Names)       // playlists: let n = Names.new()   n.push(name)
s.weigh(w)                      // after each World.think: what is heard more ranks higher
let f = Finder.new()            // one for each thread that searches, kept
s.find(w.lib, mut f, typed, 50) // fills f.songs f.artists f.albums f.lists: Vec<Hit { id, score }>, best first
```

Case, accents, half and full width are folded, Hangul is matched letter by letter while it is typed, Devanagari as written. One slip
from 4 letters on, two from 8, only where hardly anything matches as typed. Every word has to match, across title, artist and album
("artist title" works); if nothing has all of them, all but one. Scores compare across the four lists: the highest is the top hit.
An empty query leaves empty lists.

## Threads

No globals, no locks. `World`, `Library`, `Search` are read-only for every question; `think`, `spend`, `bar`, `weigh`, `set_lists` write.
Keep one owner (the worker), or build a new value and hand it over. `Queue` belongs to one thread. `Finder` is scratch space: never share it.

## Costs

`blood bench taste/`, -O3, medians on the shared laptop at load 12:

| | 3 400 songs | 100 000 songs |
|---|---|---|
| library, made and put together | 3 ms | 166 ms |
| `think` | 0.8 ms | 25 ms |
| `Search.new` | 0.8 ms | 28 ms |
| `find`: one letter, one word, slip, three words | 0.05, 0.03, 0.03, 0.06 ms | 3.0, 1.7, 1.6, 2.7 ms |
| `shuffle` 40, all | 0.8, 8 ms | 19, 512 ms |
| `radio` 25 | 0.7 ms | 11 ms |

The worst 100 000 songs there are take longer: `shuffle` of all takes 2 s when one artist has half of them or all have one title,
3.4 s when all are on one album. Each title comes once per round for four rounds, then as it falls.

`find` allocates nothing once its `Finder` is warm. Shuffles and radios do allocate: call them on a press or when the queue runs
low, not per frame. On the UI thread only `find` and the queue; everything else on a worker.

## Traps

- Indexes are only good for the library they came from. After a sync translate the queue by server id, drop what is gone, then
  `Queue.restore`. An index out of range, `NONE` included, traps, except inside `similar`. Don't write `.Label(lib.genre(x) ?? NONE)`.
- `taste` doesn't keep the server's song ids: keep your own `Vec<str>` in the order of `Builder.song`, and `dealt_at` across starts.
- A song without an album gets an album of its own with a made-up key (it begins with a zero byte): never send that to the server.
- `spend` what you put in the queue. Without it a small set of loved songs keeps coming back, each in up to four of ten shuffles.
- `artist`, `credit`, `genre` and `mood` belong to the last `song`; called before the first one, `genre` traps.
- "Various Artists" and the like are nobody: `artist` leaves them out, so `lib.artists.row(song)` can be empty.
- `think` when a song was finished, starred or thrown away, and at least hourly: nothing in here watches the clock.
