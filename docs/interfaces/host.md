# Host

`app/host.blood` joins `core` (the player without a window) to the window's `State`. `app/main.blood` is the program:
`app.main`. `app/host_drive.blood` drives the same loop off screen against a real server: `app.drive.main`.
Pictures of invented music need neither: `app.demo.main` (a window) and `app.shots.main` (files) stay as they are.

## One turn

1. `Runner.next` draws if something changed and sleeps until a descriptor rings: core's, the desktop's, or the helpers' `Bell`.
2. `Host.catch_up` sends `State.asks` as commands, then takes in every waiting `core.Event`.
3. `State.serve_covers` hands finished pictures to the window; covers the last frame missed go to core as `.Covers`.

Two helper threads (`Shop.help`) turn a `core.Library` into the window's and make pictures from cover files. The window's
thread never decodes, reads a file or waits for a lock held during I/O.

- **Stale news.** The window shows a click before core hears of it. `Music`, `Queue` and `Place` say how many commands core had
  carried out (`obeyed`); the host counts what it sent and drops what is behind. `.Covers` does not count.
- **A new library** is made ready on a helper. Events after it wait until it is on show, since they may speak of its rows.
  Open album, artist and playlist pages are found again by id.
- **Start.** `Host.settle_in` waits at most 300 ms for the saved session and library, so the first frame shows them.
- **Quit.** `.Quit` goes to core; the loop ends with `.Over`. After 1.9 s the program ends anyway.

## Environment

`CHILLIFRIES_OUTPUT`: another ALSA device, or `null` to play into nothing at the speed of music.

## Changes asked for in app files

1. `app/package.blood`, `deps`:

```blood
        Dep { name: "core", allow_ffi: true, caps: [.Clock, .Env, .Fs, .Net, .Process, .Random, .Scheduler, .Stdio] }
        Dep { name: "desk", allow_ffi: true, caps: [.Net, .Fs, .Env, .Clock, .Scheduler] }
        Dep { name: "store" }
        Dep { name: "sound", allow_ffi: true, caps: [.Clock, .Scheduler] }
        Dep { name: "objc", source: .Blood, allow_ffi: true }
```

2. `app/view_model.blood`, `Library`: `pub order: Vec<u32> = []`, the songs of the Songs page by title. Then `song_count`, `song_at`
   and `Sheet` for `.Library`, "Shuffle all" and playing from that page use `order` instead of every row of `songs`. Rows of
   `songs` are in the order core first met them, and songs the server dropped keep theirs. The host fills `order` from
   `core.Library.order` the day the field exists.
3. `app/view_model.blood`, `Player`: `pub refused: u32 = NONE`, the song that was asked for by name and could not play, until
   the next one starts; `player_title` in `app/player.blood` then shows `lib.songs[refused].fault.line()` in the artist's
   place, as COPY.md asks. Core moves on to the next song at once, so looking at the current song's own fault never shows it.
4. `app/update.blood`, `.Next`: pass over songs whose `fault` is not `.Fine`, as core does.
5. `app/stage.blood`: `visible: !s.quitting` in the window's spec, so the window goes at once and the last writes finish
   behind it.

## Asked of core

- `Player.format` has no codec, so the window writes FLAC for every song, WAV too.
