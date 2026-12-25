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
  carried out (`obeyed`); the host counts what it sent. What is behind waits, the last of each kind, until something newer says that
  core has caught up: the last command may have changed nothing, and then no newer queue comes. `.Covers` does not count.
- **A new library** is made ready on a helper. Events after it wait until it is on show, since they may speak of its rows.
  Open album, artist and playlist pages are found again by id.
  The one it replaces goes back to a helper, which frees it.
- **Start.** `Host.settle_in` waits at most 300 ms for the saved session and library, so the first frame shows them.
- **Raise.** A second launch or a media panel brings the window forward. The toolkit has no call for that, and on Linux mapping a mapped
  window does nothing, so a window that is not in front is unmapped and mapped again: X11 and GNOME on Wayland both activate it.
- **Visualiser.** `Host.keep_board` runs `Easel.ask` and `Easel.show` once a turn; the painter is a fork of its own beside the helpers.
  Its bell is watched apart from the one for news, so a picture wakes the window and draws nothing else.
- **Quit.** `.Quit` goes to core; the loop ends with `.Over`. After 1.9 s the program ends anyway.

## Environment

`CHILLIFRIES_OUTPUT`: another ALSA device, or `null` to play into nothing at the speed of music.
`CHILLIFRIES_TRACE=1`: the start as lines `trace NAME NANOSECONDS` on stderr, by the monotonic clock (`app/timeline.blood`).

## Names in other scripts

`app/host_faces.blood`. While a library is made ready the helper notes its scripts and asks `desk.system_face` for the ones not seen
before; the window installs each face in the slots of `foreign_face(script, 0..2)` before it draws that library. Lyrics do the same.
Cutting lines into pieces is `letters.blood`'s.

What is typed into a field asks for its faces the same way (`Host.fit_typed`).

## Scale of the interface

Wayland tells `ui` the screen's scale. On X11 `ui` always says 1, so `x11_scale()` asks the server itself before the window opens: `Xft.dpi`,
else the pixels and millimetres of the monitor. `Host.first_scale` gives it to the window, less where the window would not fit the screen.
`Host.rescale` follows `State.zoom()` each turn, and the choice is saved with the window's size. After `set_logical_size` it posts the new
size to the window: on Wayland nothing else tells our side of it. Each step makes a new swapchain, during which X11 shows black for 40 to
120 ms.

## Edits

The window shows an edit at once and asks for it by place; core knows entries by key. `Host.list` is the player's last queue with every
edit since applied to it, so places of one turn mean what the window meant.

- `Insert` is core's `Insert`, by place.
- An entry put in a moment ago has no key until the player's queue comes back. An edit of it in that moment is dropped, and that queue
  puts the window right.
- Playlists go by id. When `Playlists` comes, the open page, the way back, the search results and the source follow their playlist to
  its new row, also from the made-up id to the real one (`was`).
- After `SignOut` everything is ignored until core's door is shut: it is about the listener who left.

## Media panels

The current song's cover is laid out as a file in `<cache>/panel`, one at a time, under a new name for each song.

## Changes asked for

1. **core**: say when the commands are carried out, also when they changed nothing. Without it a queue that waits (above) comes on show
   only with the next news of the music, which for a paused player can be never. `events.blood`, in `Event`:

   ```blood
   /// So many commands have been carried out, and all that came of them was told before this.
   Obeyed(u64)
   ```

   `player.blood`, in `Runner` beside `told_rev`: `told_obeyed: u64 = 0`; and as the last thing in `Core.tell_window`:

   ```blood
   if m.obeyed != r.told_obeyed {
       r.told_obeyed = m.obeyed
       c.post.tell(.Obeyed(m.obeyed))
   }
   ```

   Then in `Host.learn`: `.Obeyed(n) => n` in the first match, and only news other than `Obeyed` is pushed to `h.late`. Proven in a copy:
   `drive storm:SEED sum`, then `drive sum` gives the same queue for 14 seeds of 14. The host that dropped old news: 4 of 6. The host as it is
   now, without `Obeyed`: 4 of 4.
2. **core**: `Mind.promises` leaves out a star that is on its way to the server while the listener has taken it back already, since `want`
   equals `server` then. Quitting in that moment leaves the star at the server. In `mind.blood`: `if w.busy || w.want != w.server`.
3. **core**: with every sixth request refused and up to 0.5 s of latency, the playlists after a restart differed from those before in
   two runs of three: one fewer once, one more once. Without the faults they were the same in every run. Not traced further.
