# App: the window

Plain data in, messages out. `draw(state, view)` only reads, `on(state, msg, cmds)` only changes `State` and leaves
`Ask`s. No server, file, sound or thread is known here. `host.blood`, `host_drive.blood` and `main.blood` join it to the
engine and are described in `host.md`.

## Commands (from the project root; fonts are found at `app/assets/fonts`)

```
blood build app.shots.main -o shots   ./shots FOLDER [PAGE,PAGE] [WIDTH]   every page at 2x as PNG, no window
blood build app.bench.main --release  ./bench                              frame, page switch and cover times
blood build app.demo.main             ./demo                               the invented library in a real window
```

`shots` pages: home albums artists songs album artist playlist ring search nothing playing sign-in paused keys trouble
bare scrolled, `board-0` to `board-5` vast slot, and with a pointer in them: over-row over-next to-next to-list to-new
sorting-next naming sorted leaving repeat. Widths: 1280 (x800), 1600 (x1000), 960 (x600).

## What the host fills

```blood
pub struct Library { songs, order: Vec<u32>, albums, artists, playlists, rings: Vec<Vec<u32>>, recent, newest }
pub fn Library.seal(mut l: Library)          // once after filling: spoken names, and `order` if it is empty
pub struct Player { song, refused: u32, playing, at_ms, since_ns, length_ms, buffered, peaks: Vec<u8>, codec, bits, rate, volume, muted, no_output }
pub struct Lyrics { synced: bool, lines: Vec<Line> }        // Line { at_ms: u32, text }
pub struct Found { artists, albums, songs, playlists }       // rows of the library
pub enum Fault { Fine, Unavailable, Unplayable }             // of a Song
pub enum Trouble { None, Offline, Unreachable, Insecure, NoLibrary }
pub enum SignInFault { None, BadAddress, Rejected, Offline, Unreachable, Insecure }
pub const NONE: u32                                          // "no such row"; the same for every index
```

- Everything is a row number (`u32`) into `Library`. `rings` is indexed by `Ring.at`. A cover is any `u32` but 0.
- `order` is the Songs page and what Shuffle all shuffles. Leave it empty before `seal` to list all of `songs`.
- `at_ms` and `since_ns` are the position and the clock (`std.perf.now_ns`) of the last report. The window works out the
  position itself, so do not send a stream of positions.
- `buffered` is in thousandths of the song. `peaks` may have any length; empty draws flat ticks.
- `refused` is a song asked for by name that could not play. Its fault then stands in place of the artist.

```blood
pub fn State.refresh(mut s: State)                              // after `lib` changed under the open page
pub fn State.answer(mut s: State, query: str, move found: Found) // reply to Ask.Search; an old query is dropped
pub fn State.grid(s: State) -> Grid;  pub fn State.song(s: State) -> Option<view Song>
pub fn Covers.retry(mut c: Covers)                              // ask again for covers that failed
pub fn Secret.clear(mut s: Secret)                              // forget the typed password (s.password.value)
```

## What the host does each turn

Take `s.asks` (`std.mem.take`) and carry them out:

`Start` (play `queue[at]` from 0), `Pause`, `Resume`, `Seek { ms }`, `Volume { level }`, `Star { song, on }`,
`Shuffle { songs }`, `Radio { song }`, `Search` (`s.query`), `SignIn` (`s.server`, `s.user`, `s.password.value`), `Quit`,
`Insert { songs, to }`, `Remove { place }`, `Move { from, to }`, `Undo` (the queue, by place), `Repeat { on }`,
`NewList { name, songs }`, `AddTo { list, songs }`, `TakeOut { list, at, song }` (`at` in the list's own order), `SignOut`.

The window has already shown the result of all but `Shuffle`, `Radio`, `Search`, `Undo` and `NewList`. If the engine
disagrees, write the truth back. After `Shuffle` and `Radio` the host sets `queue`, `at` and `player`. During a held
volume drag there is one `Volume` ask per move: keep only the last. `Quit` is asked once; finish writes, then end the loop.

## Window and views

```blood
pub fn draw(s: State, mut v: ui.View<Msg>)
pub fn on(mut s: State, move msg: Msg, mut cmds: ui.Cmds<Msg>)
pub fn stage(s: State, mut sh: ui.app.Shell<Win, Msg>, bell: i32) // the window, quit, the bell and the next beat
pub fn install_fonts(mut r: ui.app.Runner<Win, Msg>, dir: Option<str>) needs { ui.WindowHost }
pub fn fonts_dir(places: [str]) -> Option<str> needs { std.sys.Fs }
pub fn State.next_beat(s: State) -> Option<u64>                 // when the picture next changes by itself
```

Set `s.now_ns` before each turn. `next_beat` is a second, a tick or a lyric line, whichever is first, and `None` when
nothing plays: then there is no timer and no frame. Without the font files the system sans stands in.

## Songs under the hand (`carry.blood`, `order.blood`)

`takes(v, load, tap)` after a control makes it something to take along. The press is kept in `s.press` and becomes a drag
4 points on; let go before that it is the click `tap`, afterwards never. `State.goal(grid)` says what would take it, from
the pointer and the grid alone: `Next { place }`, `List { ix }` (not `fixed`), `NewList`, or `None`. The picture and the
drop both ask it. While something is carried, rows show no tint and only Escape and quitting are bound. A list with
something at its edge scrolls by itself (`EdgeTick`) and stops at its end.

Keys act on the row under the pointer or under the keyboard, whichever moved last, and are bound with that song in them.
`s.rows` is always the list's own order. A sorted table shows `s.shown`, and `place_of(from, i)` leads back.

## Covers

```blood
pub fn Bell.new() -> Bell needs { std.sys.Unix } fails { std.sys.IoError } // also ring, hush, fd, close
pub fn paint(jobs: Channel<Art>, done: Channel<Painted>, bell: Bell, load: |u32| -> Option<Vec<u8>>) needs { std.sys.Net }
pub fn State.serve_covers(mut s: State, mut w: ui.Window, jobs: Channel<Art>, done: Channel<Painted>) -> bool needs { ui.WindowHost }
pub fn prepare(file: [u8], px: u32, look: Look) -> image.Image fails { image.Error } // Look: Gray, Colour, Field
```

A view asks `s.covers.get(Art { cover, px, look })` while drawing. A miss draws the raised ground and is noted.
`serve_covers`, once per turn on the UI thread, uploads what is ready (at most 12 MB a turn) and hands out the misses;
true means draw again. At most 12 covers are in work, so fast scrolling leaves no backlog. The GPU holds at most 224
covers and 64 MB; the longest unseen goes first, never one on screen. A failed cover is not asked for again until `retry`.

## Threads

`State`, `draw`, `on` and `serve_covers` belong to the UI thread. `paint` and `prepare` belong to workers. Between them
are the two channels and the `Bell`, which any thread may ring.

## Costs

Release build, 1280 by 800, on a laptop with other builds running (load 5 on 8 threads).

| | 3,400 songs | 100,000 songs |
|---|---|---|
| Songs table, frame build while scrolling, median and p99 | 0.47 ms, 0.97 ms | 0.51 ms, 0.89 ms |
| The same, processor time | 0.53 ms | 0.55 ms |
| Allocations in 600 frames | 0 | 0 |
| Page switch, median | 0.44 ms | 0.50 ms |
| Whole turn with type and GPU at 2x, processor time of the UI thread | 1.5 ms | 1.7 ms |

Since then every row can be taken along and its names are links: 650 nodes and still no allocation. At a load of 20 the
table's frame build has a median of 0.94 ms at 3,400 songs and 1.25 ms at 100,000. Not measured again on a quiet machine.

By the clock a whole off-screen turn takes 9.8 ms; what it waits for beyond its own 1.5 ms has not been traced.
One cover from a 640 px JPEG on one worker: 2 ms for a row, 5 ms for the album grid, 6 ms for a light field.

## Keys

Ctrl/Cmd+Q is declared first and works on every page and while a field has the focus. Ctrl/Cmd: F search, Left and Right
previous and next, Up and Down volume. Plain: Space, arrows, Page Up and Down, Home, End, Enter, Escape, Backspace, 1 to 4
for the tabs, `/` search, `l` lyrics, `s` shuffle the page, `r` radio, `f` star, `m` mute, `o` repeat. On a song: `n` next,
Shift `n` last, `a` its album, Delete out of the playlist or Up next, Alt Up and Down in Up next. Ctrl/Cmd+Z takes the last
edit of the queue back. Plain letters go to the field
while one has the focus. Now playing: Left and Right move 5 seconds, Up and Down the volume.

## Traps

- The toolkit asks only the nearest listener (`on_input`) about the wheel, whatever it answers. A row that listens for
  its focus has to pass the wheel on by itself.
- What the pointer pressed loses the keyboard again (`rest_focus`), or the next key would draw a frame around it.
- An empty field writes its name in the colour of its text. Give it a clear one where nothing may show.
- Declare `act(...)` last in its stack: it is the button, the hover tint and the focus frame, and must lie on top.
- `cmds.focus(id)` for a control the last frame did not have is dropped silently. Set it through `focus_on` in
  `update.blood`, which asks again one frame later (`Msg.Settle`).
- Blending is linear. White at 1.1 % is the whole hover tint; 8 % would be mid gray.
- Scroll places are `f32`. At 100,000 rows (4.8 million points) one step is half a point.
- A new page band goes into `fill_sheet` in `state.blood`; drawing, keys, scrolling and the scroll bar follow from it.
- All strings come from `docs/COPY.md`.
