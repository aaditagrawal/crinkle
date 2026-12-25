# pane

A surface of its own for one moving picture, over the window and under the pointer. While it is up the window is not drawn for the picture,
and the display takes only what changed of it. The package knows nothing of music, dots or the toolkit: it gets the window by its native name and
pixels. What it needs of the system is one service, `pane.Sys`, which a program provides.

```blood
pub enum Native { None, X11 { window }, Wayland { display, surface }, Mac }      // the window, as its system knows it
pub struct Spot { x, y, w, h, times }                                            // the window's pixels; `times` of them are a unit of the display
pub struct Env { display, authority }                                            // how the X server is found

pub enum No { Never, NotNow }
Pane.open(window, grey: u8, env) -> Pane fails { No }  // initially hidden, grey behind clear pixels
Pane.sit(mut p, spot, px) fails { No }                // up, with this picture
Pane.show(mut p, px, marks: [u64], side: u32)       // the same picture after changes: squares of `side` pixels, a bit for each
Pane.is_seen(mut p) -> bool                         // the last one was on the screen: time for the next
Pane.seen_ns(p) -> u64                              // when; 0 where nobody knows (the Mac)
Pane.brace(mut p) -> i32    Pane.unbrace(mut p)     // around `wait`
wait(display: i32, other: i32)                      // sleeps until the display speaks or `other` can be read
Pane.hide(mut p)                                    // away together with the window's next frame, which must come
Pane.covers(p, spot)   Pane.is_up(p)   Pane.trouble(p) -> Option<No>
Pane.rest(mut p)                                    // the memory back, while it is not up
Pane.close(mut p)                                   // before the window and its display close
```

`px` is tight RGBA, straight alpha, sRGB, `w` by `h`: what `viz.Screen.pixels` is, and `marks` with `side = cell * viz.PATCH` what its
`paint` leaves behind. One lock around a pane is enough: the painter calls `show` and `is_seen`, the window's thread the rest, `wait` stands outside.

## How each system does it

| | The surface | The picture | Paced by | Up and away in one frame with the window |
|---|---|---|---|---|
| X11 (`x11.blood`) | a child window on a connection of its own (`wire.blood`), without events, so clicks and keys go to the window | MIT-SHM: a pixmap in shared memory where the server offers that; Present with only the changed region | `CompleteNotify` | the window's own picture lies under it, at the same place |
| Wayland (`wayland.blood`) | a `wl_subsurface` with an empty input region, on the toolkit's connection, for it has to be, with a queue of its own | two `wl_shm` buffers, the box around the changes as damage | `wl_surface.frame` | synchronised for that moment, else on its own |
| macOS (`mac.blood`) | a `CALayer` on the window's `CAMetalLayer` | three `IOSurface`s | the window server lets go of one; `occlusionState` | the layer goes 20 ms after the window drew |

- Only changed squares are written (`ground.blood`), and a buffer that missed a picture copies those from the one before (`leaves.blood`).
- A missing display capability returns `Never`. A temporary failure returns `NotNow`. The app keeps drawing in the window,
  retries temporary failures after ten seconds and then once a minute, and stops retrying after five failures.
- Fractional scales on Wayland: `ui` gives the compositor buffers of a whole scale and lets it make them smaller. The pane does the same and begins and
  ends on pixels that stay whole, or its edge would be mixed with what lies beside it.
- A display that shows nothing (minimised, another workspace) never says "seen", so the painter sleeps. The Mac doesn't tell; there it looks
  four times a second.

## How `app` uses it

`app/board.blood`: `Easel.raise`, `stays` and `land`, all called from `Easel.show`, once a turn of the window.

- **Up** when the board kept its place for 120 ms, plays, nothing in the window moves, and nothing lies over it. `State.board_seat` knows what
  is open or carried, and `seat_of` looks at the last frame for anything declared after the board that covers a part of it.
- **Away** at the first turn where one of that is no longer so. The window takes the picture from the painter and draws it in the same frame.
- A pane that broke or could not be had is not tried again (`grounded`): the window goes on drawing the board.
- **The window's name.** `ui` keeps it to itself, so `app/stand_in.blood` hears it on the way: from `MapNotify` on X11, from
  `wl_display_connect` and `wl_proxy_add_listener` on Wayland. On the Mac `NSApplication` tells.
- **Quit.** On Linux `ui` closes window and display before it says so. `Stage` therefore asks for `.Quit` first (`on_close`), and `Host.turn` closes the pane
  in the turn that quits.

Tests: `blood test pane/` (the ground, the wire; on a Mac also the layer, in a window that is never shown).
