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

## Names in other scripts

`app/host_faces.blood`. While a library is made ready the helper notes its scripts and asks `desk.system_face` for the ones not seen
before; the window installs each face in the slots of `foreign_face(script, 0..2)` before it draws that library. Lyrics do the same.
Cutting lines into pieces is `letters.blood`'s.

## Edits

The window shows an edit at once and asks for it by place; core knows entries by key. `Host.list` is the player's last queue with every
edit since applied to it, so places of one turn mean what the window meant.

- `Insert` right after the current song is `PlayNext`, behind all that was asked for `Append`. Anywhere between, core has no command:
  the host sends `PlayNext` and moves the entries that belong before them back in front, then takes that many steps for the next `Undo`.
- An entry put in a moment ago has no key until the player's queue comes back. An edit of it in that moment is dropped, and that queue
  puts the window right.
- Playlists go by id. When `Playlists` comes, the open page, the way back, the search results and the source follow their playlist to
  its new row, also from the made-up id to the real one (`was`).
- After `SignOut` everything is ignored until core's door is shut: it is about the listener who left.

## Media panels

The current song's cover is laid out as a file in `<cache>/panel`, one at a time, under a new name for each song.

## Changes asked for

1. **core**: `Insert { songs: Vec<u32>, to: u64 }`, one edit and one step to undo. More than 31 entries before the place exceed
   what `Queue` remembers, and `Undo` then can't take the whole drop back. In `queue.blood`, `insert_next` with `to` clamped to
   `q.at + 1..=q.list.len()`; in `host.blood`, `Host.insert` becomes one line.
2. **app**: `core.Event.Unsaved { queue, settings }` has no place in `State`. `pub unsaved_queue: bool` and `pub unsaved_settings: bool`
   beside `trouble`, drawn as `Can't save changes`; the host fills them in `Host.learn`.
3. **nav**: an address without a scheme that answers nothing to a TLS greeting takes 24 s to say `Server unreachable`.
