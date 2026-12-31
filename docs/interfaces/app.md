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

`shots` pages: home lit albums artists songs album artist playlist ring search nothing playing sign-in paused keys trouble
bare scrolled, `board-0` to `board-5` vast vast-tide slot beside beside-up, and with a pointer in them: over-row over-next to-next to-list to-new
sorting-next naming sorted leaving repeat queue filters filtered pick-lists starred-albums starred-artists list-name list-bin list-order next-tools; with nothing played yet: fresh to-fresh; an empty playlist: empty-list; the keyboard on a tab: focus.
Now playing: two-lines three-lines three-beside (long titles) hour hour-playing (a song of a day) plain plain-side (words without
times) rest opening (pauses) line-focus folded-playing long-playing unsynced.
States: rail-bottom no-lib offline folded ended bottom short-list typing-search world-search, huge huge-playing huge-songs (the longest
numbers), sign in as err-address err-rejected err-offline err-secure sign-empty signing, the pointer as `hov-` and the keyboard as
`foc-` (`foc-8` is eight times Tab).
Widths: 1280 (x800), 1600 (x1000), 960 (x600), 2560 (x1440).

## What the host fills

```blood
pub struct Library { songs, order: Vec<u32>, albums, artists, playlists, rings: Vec<Vec<u32>>, recent, newest, joined, heard }
pub fn Library.seal(mut l: Library)          // once after filling: spoken names, `order` if it is empty, and `known`: before that no count shows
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
- `joined` (every song there is, the oldest first) and `heard` (by last play, the latest first, some hundred) make the field on
  Home. Raise `s.field.turn` when a star, a play or the library changed.
- `at_ms` and `since_ns` are the position and the clock (`std.perf.now_ns`) of the last report. The window works out the
  position itself, so do not send a stream of positions.
- `buffered` is in thousandths of the song. `peaks` may have any length; empty draws flat ticks. Missing slices are 0; the bars
  are scaled to the song once its last slices are there or `buffered` is full.
- `refused` is a song asked for by name that could not play. Its fault then stands in place of the artist.

```blood
pub fn State.field_job(mut s: State) -> Option<FieldJob>        // once a turn; give it to a worker, `job.light()` takes 4 to 35 ms
pub fn State.hang_field(mut s: State, mut w: ui.Window, made: FieldMade)   // its answer, on the window's thread; draw again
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
`Insert { songs, to }`, `Remove { place }`, `Move { from, to }`, `Batch { places, edit }`, `ShuffleRest`, `Undo` (the queue, by place), `Repeat { on }`, `RepeatAll { on }`, `StarCollection`,
`NewList { name, songs }`, `AddTo { list, songs }`, `TakeOut { list, at, song }` (`at` in the list's own order), `SignOut`,
`Kin { artist, name }` (`State.learn_kin` takes the answer, whenever it comes).

The window has already shown the result of all but `Shuffle`, `Radio`, `Search`, `Undo` and `NewList`. If the engine
disagrees, write the truth back. After `Shuffle` and `Radio` the host sets `queue`, `at` and `player`. During a held
volume drag there is one `Volume` ask per move: keep only the last. `Quit` is asked once; finish writes, then end the loop.

## Window and views

```blood
pub fn draw(s: State, mut v: ui.View<Msg>)
pub fn on(mut s: State, move msg: Msg, mut cmds: ui.Cmds<Msg>)
pub fn stage(s: State, mut sh: ui.app.Shell<Win, Msg>, bell: i32) // the window, quit, the bell and the next beat
pub fn Faces.of(move dir: Option<str>) -> Faces                // the folder of `fonts_dir`
pub fn Faces.follow(mut f: Faces, mut r: ui.app.Runner<Win, Msg>, s: State) needs { ui.WindowHost }   // before each frame
pub fn fonts_dir(places: [str]) -> Option<str> needs { std.sys.Fs }
pub fn State.next_beat(s: State) -> Option<u64>                 // when the picture next changes by itself
```

Set `s.now_ns` before each turn. `next_beat` is a second, a tick or a lyric line, whichever is first, and `None` when
nothing plays: then there is no timer and no frame. Without the font files the system sans stands in.

## Library and queue views

`State.filtered` holds the applied local filter results in library order. `Songs` sorts that slice and uses the same display order for playback. `Queue` uses `rows` for matching songs and `queue_view.places` for their original positions. The host resolves positions to entry keys before sending a batch.
The playlist picker tracks destination ids across refreshes. Album and artist stars use separate id sets and leave song ratings and stars unchanged.

## Songs under the hand (`carry.blood`, `order.blood`)

`takes(v, load, tap)` after a control makes it something to take along. The press is kept in `s.press` and becomes a drag
4 points on. Let go before that it is the click `tap`; also within 0.2 s, wherever the hand is by then, and when it never was 16 points
away and nothing there takes the load. `State.goal(grid)` says what would take it, from
the pointer and the grid alone: `Next { place }`, `List { ix }` (not `fixed`), `NewList`, or `None`. The picture and the
drop both ask it. `State.grid()` is `Grid.bared()` while nothing plays and nothing is queued: `centre` reaches the window's edge
and `side` stays what it will be. What is carried brings the column over the page without changing the grid. `on` ends with
`keep_place`: when the centre changes its width the row at the top and the cover under the keyboard stay. While something is carried, rows show no tint and only Escape and quitting are bound. A list with
something at its edge scrolls by itself (`EdgeTick`) and stops at its end.

Keys act on the row under the pointer or under the keyboard, whichever moved last, and are bound with that song in them.
`s.rows` is always the list's own order. A sorted table shows `s.shown`, and `place_of(from, i)` leads back.

## Covers

```blood
pub fn Bell.new() -> Bell needs { std.sys.Unix } fails { std.sys.IoError } // also ring, hush, fd, close
pub fn paint(jobs: Channel<Art>, done: Channel<Painted>, bell: Bell, load: |u32| -> Option<Vec<u8>>) needs { std.sys.Net }
pub fn State.serve_covers(mut s: State, mut w: ui.Window, jobs: Channel<Art>, done: Channel<Painted>) -> bool needs { ui.WindowHost }
pub fn prepare(file: [u8], px: u32, look: Look) -> image.Image fails { image.Error } // Look: Gray, Colour, Field, Lamp (the playing song in the field; `px` is `glow_name`)
```

A view asks `s.covers.get(Art { cover, px, look })` while drawing. A miss draws the raised ground and is noted.
`serve_covers`, once per turn on the UI thread, uploads what is ready (at most 12 MB a turn) and hands out the misses;
true means draw again. At most 12 covers are in work, so fast scrolling leaves no backlog. The GPU holds what
is on screen and as much again above and below, or the fullest page of the last 20 seconds beside it, at least 8 MB and at most 224
covers and 64 MB; the longest unseen goes first, never one on screen or draining away. One above 2 MB goes a second after its last
use. `colour_cover` lets the gray one go once the colour has flooded in. A failed cover is not asked for again until `retry`.

## The visualiser (`board.blood`)

`V` or a click advances through `viz.KINDS`. The cover choice and design are saved as the `page` of
`core.Look` (`cover:NAME`, `board:NAME`). `State.board_place` gives the exact canvas in the sidebar, the cover square,
the right panel of Now Playing or the full screen. `Board.companion` selects Lyrics or Visualiser explicitly, or follows
the song automatically. Fullscreen leaves the current page in place, so returning requires no navigation.

```blood
pub fn Easel.new() -> Easel;  Easel.stop(e);  Easel.close(move e)
pub fn Easel.paint(e: Easel, move ears: sound.Tap)              // give it a thread; sleeps while there is nothing to paint
pub fn Easel.ask(e: Easel, mut s: State) -> Option<u32>         // each turn: what to paint now; a cover whose colours it lacks
pub fn Easel.dress(e: Easel, cover: u32, move made: viz.Cover)  // those colours, from `cloth(file)` on a worker
pub fn Easel.show(e: Easel, mut s: State, mut slot) -> bool     // each turn: hangs up a new picture; true means draw anew
```

- One picture is under way at a time. The painter paints, rings a bell of its own, and waits until the window says that the
  screen took it. A window nobody sees never says so. Paused, calm (one still pose) or without a board nobody waits for a timer.
  X11 does not tell a minimised window apart, so `stand_in.blood` listens for it (`is_hidden`). A window merely covered under X11 goes on.
- A page without a board keeps the last picture on the card, 1 to 8 MB. Whoever releases it has to make the painter paint again: a paused
  one has settled, and `turn_to` does not notice that the board was away.
- A board that is opened while paused strikes a pose (`viz.Deck.pose` at `POSE_LIGHT`), once more when its cover comes, and keeps it until music sounds.
- A new picture replaces the image in the last frame and flushes it: nothing is declared, laid out or shaped.
- It is drawn for the moment it will be seen: `SEEN_AFTER_S` and half the time it stays. A click track in the null output is seen
  within 20 ms of when it is heard, at both paces; the test is in `board_tests.blood`.
- Pace: a board up to 250,000 square points gets a picture for every second refresh, 30 a second. A larger one gets one for every
  refresh, and for every second when they cost more than 6 % of a core, until eight seconds in a row were cheap (`Painter.pay`).
- `stage` leaves out `on_change` while music plays and the last turn brought no message (`Board.quiet`): `ui` asks the X server six
  questions for it, twice a turn. It asks once a second all the same, so a change of focus or scale is not missed for longer.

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
A table of names in many scripts costs about half as much again as a plain one (0.82 ms beside 0.54 ms at a load of 16; under more load
1.4 to 1.9 beside 1.0 to 1.2) and allocates nothing either.

By the clock a whole off-screen turn takes 9.8 ms; what it waits for beyond its own 1.5 ms has not been traced.
One cover from a 640 px JPEG on one worker: 2 ms for a row, 5 ms for the album grid, 6 ms for a light field.

## Keys

Ctrl/Cmd+Q is declared first and works on every page and while a field has the focus. Ctrl/Cmd: F search, Left and Right
previous and next, Up and Down volume. Plain: Space, arrows, Page Up and Down, Home, End, Enter, Escape, Backspace, 1 to 4
for the tabs, `/` search, `l` lyrics, `s` shuffle the page, `r` radio, `f` star, `m` mute, `o` repeat, `v` next visualiser; over a visualiser `f` is the whole window. On a song: `n` next,
Shift `n` last, `a` its album, Delete out of the playlist or Up next, Alt Up and Down in Up next and in an own playlist, F2 its name. Ctrl/Cmd+Z takes the last
edit of the queue back, or the deletion of a playlist. Plain letters go to the field
while one has the focus. Now playing: Left and Right move 5 seconds, Up and Down the volume.
Ctrl/Cmd `+`, `-` and `0`: a larger, a smaller and the desktop's own interface, also while signing in.

A letter goes by what the layout says, and by the key's place where the layout is not Latin (Russian, Greek, Hebrew, Arabic, Thai, Hindi).
On Linux `stand_in.blood` puts itself before the two xkbcommon calls with which `ui` reads a key, so all of `ui`'s own chords, Ctrl+Q first
among them, follow too. What is typed into a field stays as the layout has it: the host says each turn whether one has the caret
(`tell_typing`). A `main` that opens a window calls `stand_in()` before anything starts a thread. Elsewhere `same_place(mut v, letter, mods) { msg }` binds the letter and its neighbours in those layouts. Bind plain and
Ctrl/Cmd letters with it.

## Scale

`State.zoom()` is the interface's scale in thousandths: `chosen_scale`, or `desk_scale` while that is 0. `.Rescale(1 | -1 | 0)` steps through
`SCALES` (750 to 1600) and never up to where the window would be smaller than `MIN_W` by `MIN_H`. The window keeps its size on the screen.

## Text in any script

Draw every name with `words`, `words_button` or `words_over` (`letters.blood`), and measure it with `words_width`. A line the window's family can write
is one plain run. Any other is cut into pieces by script, each in its own face, on one baseline, with one ellipsis; words in Arabic and
Hebrew stand from right to left. Over several lines a word is parted only when it is wider than one; before that happens a
title is set smaller (`holds_words`, `lines_over`). Ask for all sizes at once with `ask_words`. A text field is one run in one face, so give it `field_face(text, weight)`: the face that says most of the text.
A field with emoji among Latin letters therefore writes the letters in the emoji's face too.

## Traps

- `ui` paints selected text in a field on a blue of its own that no theme reaches, and on X11 it knows no input method; on Wayland it does.
- The toolkit asks only the nearest listener (`on_input`) about the wheel, whatever it answers. A row that listens for
  its focus has to pass the wheel on by itself.
- What the pointer pressed loses the keyboard again (`rest_focus`), or the next key would draw a frame around it.
  It also marks an older search when `/` or Ctrl/Cmd+F asks for the field (`mark_query`), so that the next letter replaces it.
- The rail brings a playlist into view when it is opened or just made (`show_list`, `State.made`).
- The rail jumps (`State.rail_jump`) to the cell of a new name. While it glides the cell is not declared, so it can't take the caret,
  and the first letters typed would be keys of the player.
- Quitting drops a name that is still being typed. One confirmed with Enter is sent, or kept on the disk for the next run.
- Only the toolkit's own paint knows the focus. `rest_focus` puts it in `s.focus` for what `ui` can't paint, the line under a
  link (`Link.focus`), and answers true when that needs a frame. Call it once a turn, after the input.
- An empty field writes its name in the colour of its text. Give it a clear one where nothing may show.
- Declare `act(...)` last in its stack: it is the button, the hover tint and the focus frame, and must lie on top.
- `act` has its frame only while `State.framing` says that something is pressed or shows the keyboard, which the host sets each turn.
  A clear border is still drawn, and as it lies over text it starts a new run of draws: 122 instead of 66 a frame on Home.
- `cmds.focus(id)` for a control the last frame did not have is dropped silently. Set it through `focus_on` in
  `update.blood`, which asks again one frame later (`Msg.Settle`).
- Blending is linear. White at 1.1 % is the whole hover tint; 8 % would be mid gray.
- Scroll places are `f32`. At 100,000 rows (4.8 million points) one step is half a point.
- A new page band goes into `fill_sheet` in `state.blood`; drawing, keys, scrolling and the scroll bar follow from it.
- All strings come from `docs/COPY.md`.
