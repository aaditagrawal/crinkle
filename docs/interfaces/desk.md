# desk

Media keys, media panels, sleep, one running copy, and fonts. Linux: D-Bus (MPRIS2, logind) in Blood.
macOS: Now Playing, remote commands and sleep through `pkg/objc`. A missing or lost bus, a bad folder or
a missing panel never fails and never blocks the player.

## Wiring

In the program's `package.blood`:

```blood
Dep { name: "desk", allow_ffi: true, caps: [.Net, .Fs, .Env, .Clock, .Scheduler] }
Dep { name: "objc", source: .Blood, allow_ffi: true }   // needed because `main` provides `desk.Host`
```

```blood
provide { ui.WindowHost, std.sys.Host, std.tasks.PoolTasks, desk.Host } {
    let s = desk.start(desk.Options { note: "" })?
    let .First { desk: d } = move s else { return 0 }    // another copy runs and now shows itself: leave
    defer d.close()                                      // after the scope below
    scope {
        let job = fork { d.serve() }
        // the window's loop; in the shell declaration: sh.fd(d.wake_fd(), .Desk)
        d.stop()
        job.join_ok()                                    // the compiler insists on the join
    }
}
```

Call `start` before opening the window, so a second launch never flashes one.

## API

```blood
pub fn start(o: Options) -> Start needs { std.sys.Fs, std.sys.Env, std.sys.Net, std.sys.Poll, std.sys.Unix, Sys, Panel } fails { std.sys.IoError }
pub enum Start { First { desk: Desk }, Second }
pub struct Options {
    name: str = "Crinkle"            // shown to people
    entry: str = "crinkle"           // desktop file without .desktop, and the end of the bus name
    note: str = ""                       // handed to the running copy, up to NOTE_MAX (4096) bytes
    session_bus: Bus = .Default          // .Default | .None | .At { address: "unix:path=..." }
    system_bus: Bus = .Default
    folder: Option<str> = .None          // lock and socket; default $XDG_RUNTIME_DIR, on macOS ~/Library/Caches/<entry>
}

pub fn Desk.publish(d: Desk, now: NowPlaying) needs { std.sys.Clock, Panel }
pub fn Desk.next(d: Desk) -> Option<Event> needs { std.sys.Net }        // never waits
pub fn Desk.wake_fd(d: Desk) -> i32                                     // readable while events wait
pub fn Desk.serve(d: Desk) needs { Sys, std.sys.Net, std.sys.Poll, std.sys.Clock }   // blocks until stop
pub fn Desk.stop(d: Desk)
pub fn Desk.close(move d: Desk) needs { std.sys.Fs, std.sys.Net, std.sys.Poll, Panel }

pub struct NowPlaying {                  // every field has a default; id "" means nothing is loaded
    id, title, artist, album, album_artist: str
    art_path: str                        // absolute path of a cover file, "" for none; not a URL
    track, disc: u32
    genres, composers: Vec<str>
    year, bpm, plays: u32
    rating: u8                           // 1 to 5, 0 for none
    played: i64                          // heard last, Unix ms
    lyrics: str                          // a line each
    starred: bool                        // the star, and the place in the queue from 0: only the Mac shows them
    place, queued: u32
    length_ms, position_ms: u64
    status: Status                       // Stopped | Paused | Playing
    volume: f64                          // 0.0 to 1.0
    shuffle: bool
    repeat: Repeat                       // Off | Track | Queue
    can_play, can_next, can_previous, can_seek: bool
}

pub enum Event {
    PlayPause, Play, Pause, Stop
    Next, Previous                                  // paused stays paused, as MPRIS wants it
    SeekTo { ms: u64 }, SeekBy { ms: i64 }          // already kept inside the song when its length is known
    SetVolume { level: f64 }                        // 0.0 to 1.0
    SetShuffle { on: bool }, SetRepeat { mode: Repeat }, SetStar { on: bool }
    Raise { note: str }                             // a second launch, or the media panel (note "")
    Quit, Sleep, Wake
    Still { on: bool }                              // less motion wanted, or no longer; at the start only if so. The same wish may come twice on a Mac
    Strong { on: bool }                             // more contrast wanted, told as `Still` is
    Light { on: bool }                              // the desktop is light, told as `Still` is; the app heeds it on its very first start only
}
```

Menus on a Mac:

```blood
pub fn lay_menus(name: str) needs { Panel }   // once, after the window opened: About in the menu bar, and play, next and previous in the Dock
```

Closing the window on a Mac:

```blood
pub fn hide_on_close() needs { Panel }   // once, after the window opened: the red button and Cmd+W hide the program as Cmd+H does
```

`ui` reports a closed window and Cmd+Q as one and the same event, so closing must never reach it. What still does (Cmd+Q,
Quit in the menu and in the Dock, logging out) is a wish to quit. On Linux the call does nothing.

While `status` is `Playing` the machine does not idle to sleep, though its screen may: a portal wish on Linux, an
`NSProcessInfo` activity on the Mac, which `pmset -g assertions` shows as "Playing music". Paused or stopped takes it back.

Fonts:

```blood
pub fn load_fonts(folder: str) -> u64 needs { FontSys, Panel, std.sys.Fs }   // .ttf/.otf files taken, for this process only
pub enum Script { Own, Arabic, Hebrew, Devanagari, Bengali, Gurmukhi, Gujarati, Tamil, Telugu, Kannada,
                  Malayalam, Sinhala, Thai, Hangul, Japanese, Chinese }
pub fn Script.index(s: Script) -> u8                                         // Own 0, others 1 to 15
pub const FOREIGN: [Script; 15]
pub struct Run { from: u64, to: u64, script: Script }
pub fn next_run(text: str, from: u64) -> Option<Run>
pub fn system_face(s: Script) -> Option<str> needs { FontSys }               // family for `Window.font`
```

After `load_fonts`, `r.font(slot, "Geist", weight)` (0 regular, 1 medium, 2 semibold, 3 bold), `"Geist-Light"` and
`"Geist Mono"` resolve by name. Registering a file by its path, as `app` does, works without `load_fonts`.

Titles in other scripts: the Linux text engine has one face per run, and its only fallback has no Korean, Japanese or
shaped Devanagari. Cut the line and give each run its own slot:

```blood
let at: u64 = 0
while desk.next_run(title, at) is .Some(run) {
    let face = if run.script is .Own { REGULAR } else { 32 + run.script.index() }
    // a text box as wide as v.measure_text(title[run.from..run.to], ui.Font.sized(pt, face)), in a row
    at = run.to
}
```

Fill slot `32 + index` with `r.font(slot, desk.system_face(script)?, weight)` when a script first turns up; each weight
shown needs its own slot. A plain Latin title is one run. On macOS every line is one run and `system_face` is `.None`:
the system falls back by itself.

## Threads

- One pool task runs `serve`. It sleeps in one poll and wakes only for the bus, a second launch, or a `publish` that
  changed something. The pool adds threads for blocked tasks (12 ran at once on one core), so it starves nobody.
- `publish`, `next` and `close` belong to the UI thread (on macOS they talk to AppKit). `stop` may be called anywhere.
- Declare `sh.fd(d.wake_fd(), msg)` every turn and take events with `next` until `.None` when it arrives.

## The note of a second launch

`app/launch.blood` writes and reads it: `window`, `play-pause`, `next` or `previous`, then a space and the token by which the desktop lets a
window come forward, if there is one. An empty note asks for the window. `Raise` carries it to the first copy.

## Costs (this laptop, release build)

- `publish` with nothing new: 120 to 145 ns, no allocation. Call it every turn.
- `start`: 0.1 to 4 ms. A second launch: 0.2 ms, or 1.5 s if the first copy hangs. If the first copy is quitting, it waits up to
  5 s for the place and then runs.
- `load_fonts` for the six files: 3.5 ms, plus 18 to 22 ms for Fontconfig's first start, which the window pays anyway.
- `system_face`: 1.3 ms or more each. All fifteen take about 20 ms, so do not ask for them at start.
- `next_run`: no allocation; one pass over the run.

## Traps

- Events are wishes. Nothing changes on the panel until the app acts and publishes the new state.
- While `status` is `Playing` the machine does not idle to sleep; pausing, stopping and leaving let it again. Linux: the portal's
  `Inhibit` (sleep only, the screen may still go dark), else `org.freedesktop.PowerManagement`; macOS: an `NSProcessInfo` activity. Both
  end with the process. Nothing to call.
- `can_*` false means the matching command is ignored without an event. All are false in an empty `NowPlaying`.
- Publish the position every turn or only on changes: time passing is not news, a jump of more than 300 ms is a seek.
- `Sleep` does not hold the machine back when somebody closes the lid. Act on it at once; it is not certain to arrive before the lid is shut.
- If the bus name is taken, the desk uses `org.mpris.MediaPlayer2.<entry>.instance<pid>`.
- A lost bus is dialled again after 1, 5 and 30 s, then only when something is published.
- Chinese characters alone count as Japanese; kana, hangul or bopomofo in the same text decide otherwise.
- The socket path must fit 107 bytes. With a longer `folder` a second launch still leaves, but its note is lost.
- `Panel` can be replaced in tests by a layer that does nothing; see `NoPanel` in `desk/desk_tests.blood`.
- `Desk` is not marked `linear` because a `linear struct` cannot be lent to a `fork`; its descriptors still force `close`.
