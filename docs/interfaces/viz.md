# viz

Sound in, dots out. Pure: no I/O, no clock, no random, nothing `needs` a capability; times and seeds are arguments. Two parts: an
`Ear`, which knows what the music does at a moment, and a `Deck`, one design with its board of dots and its pixels.
From another package write every name in full: `viz.Deck.open(..)`, `viz.KINDS`.

## Designs, in the order of the key

| `Kind` | The idea | Made from |
|---|---|---|
| `Relief` | The cover is a panel of low plaster in a dark room; the music moves four lamps over it, and how far they reach is how large this part of the song is. | cover |
| `Sheets` | Left and right channel each punch their own strip of paper, the strips run against each other, light falls through where two holes meet: a steady beat stands still as columns. | song |
| `Overstrike` | A nine-pin head prints the cover over the length of the song, page over page; quiet passages leave pale bands, loud ones scars. | both |
| `Rooms` | A floor plan with a room for every range of the sound, as large as its share, hatched as thick as it is loud; a new part of the song is a new plan. | song |
| `Recall` | The song is one groove that winds inwards; when the music repeats itself, a light runs through the old part of the groove in step with it. | song |
| `Strata` | A core drilled out of the song: every chord a slab, the present on top, the past pressed together below, every strike a bright seam that sinks. | song |
| `Waterfall` | A spectrogram: time to the left, 40 Hz to 14 kHz upwards, brightness and size are level; the spectrum of this instant stands at the right edge with its peaks. | song |
| `Recorder` | A strip chart: treble, voice, bass and all of it (hatched) in decibels, each with a pen and its figure, and the strikes of three ranges on the paper's edge. | song |

Calm: Relief, Overstrike, Recall, Strata. Lively: Sheets, Rooms, Recorder. Waterfall is as calm as the song.

## Calls

```blood
pub enum Kind { Relief, Sheets, Overstrike, Rooms, Recall, Strata, Waterfall, Recorder }          pub const KINDS: [Kind; 8]
Kind.name(k) -> str                                                          // for settings; the app shows no names

Ear.open(rate: u32, channels: u64 = 2) -> Ear fails { Deaf }                 // 8 to 768 kHz, 1 or 2 channels
Ear.start(mut e, length: f32, lufs: f32 = 0.0)                               // another song; both 0 when unknown
Ear.seek(mut e, at: f64)                                                     // the next frame pushed is the one at `at` seconds
Ear.push(mut e, pcm: [f32])                                                  // the next frames, interleaved, any number of them
Ear.look(mut e, moment: f64)                                                 // seconds; fills `e.now` with what is heard then
Ear.rest(mut e, dt: f32)                                                     // instead of `look` while paused

Deck.open(kind, width, height, scale: f32, seed: u64, length: f32) -> Deck   // a place in points on a screen with that scale
Deck.dress(mut d, move cover: Cover, coloured: bool)                         // again after every new song or cover
Deck.start(mut d, seed: u64, length: f32)                                    // a new song on the same board
Deck.step(mut d, now: Frame, dt: f32)        Deck.paint(mut d) -> bool       // false: the pixels are the same as before
Deck.still(d) -> bool                                                        // paused and settled
Deck.pose(mut d, seed: u64)                                                  // one still picture, for reduced motion
Cover.from_rgba(px: [u8], w: u64, h: u64) -> Cover        Cover.none() -> Cover
```

- `deck.screen` has `pixels` (tight RGBA, sRGB, straight alpha, clear between the dots), `width`, `height`: hand them to
  `w.replace_image`. Show the image `deck.wide` by `deck.tall` points large, in the middle of its place; the ground shows through.
- `seed` is the song's own number: the same song always looks the same. Two boards of one song need only one ear.
- A design is chosen by opening another `Deck`; the ear goes on. Overstrike then prints what was missed at once. Recall and
  Strata remember only what they saw.
- `Deck.of(kind, cols, rows, cell, seed, length)` makes a board of so many dots, 8 by 8 up to 320 by 180. `open` picks the pitch.
- `Cover.from_rgba` with a broken size gives `Cover.none()`, an even grey slope. 100 to 300 pixels a side are plenty.

## Quiet and loud

Judged on five real songs (dense and loud, soft piano, beats, voice, a film score with long quiet stretches), tested on made-up ones.

- A soft passage keeps light and movement. Relief opens its eye in the dark and closes it in lasting brightness, over seconds, so a
  strike or a drop still comes with all its force and a loud master is no white block.
- A strike shows within two pictures on every design. Sheets: the lamp behind the paper flares. Overstrike: the print trembles with
  the range of each pin. Recall: a wave runs inwards. Strata: the slab on top lights up, and the last seconds stay in its soft edges.
- In silence the paper of Sheets and the lamps of Relief stand still. The head, the needle and the core go on with the song.
- Light that moves a whole board goes in steps too small to see (`notch`, `hold`), or every dot would be drawn anew.

## What it needs from `sound`

The tap of docs/interfaces/sound.md, as it is: a copy of the frames around what is **heard**, taken from the output ring without a
lock and without a word to the engine. For every read:

- `samples`: `f32`, left and right in turn, 1 is full scale, after ReplayGain, before volume and fades; only frames not given
  before, in order and without a gap, of one song, at its own `rate`;
- `start()`: the time in the song of the first of them, `now`: the time in the song that is heard at this instant, both seconds;
- reaching 0.12 s in front of `now`, at least `AHEAD` (0.075 s): a strike is recognised from what follows it. With less the
  picture is right, but strikes show late;
- whether they follow the last ones, come after a jump or belong to another song, and whether music plays.

Files with more than two channels reach the tap as two. `Ear.open(rate, 8)` fails with `Deaf { rate, channels }`.

## A frame

```blood
let p = tap.read()
if p.link is .Song { deck.start(seed, length); ear.start(length) }
if p.frames > 0 {
    if p.rate != ear.rate { ear = viz.Ear.open(p.rate) catch { _ => return }; ear.start(length) }
    if !(p.link is .Follows) { ear.seek(p.start()) }
    ear.push(tap.samples())
}
if p.phase is .Playing { ear.look(p.now) } else { ear.rest(dt) }
deck.step(ear.now, dt)
if deck.paint() { image = w.replace_image(image, deck.screen.pixels, deck.screen.width, deck.screen.height) }
```

- Ask for the next frame while music plays or `!deck.still()`. A pause sinks to a third of its light in 0.5 s, then `still()` is
  true, `paint()` false, and no frame is needed until the music goes on. It comes back in 0.25 s.
- `look` takes the time at which the picture will be **seen**: add the wait for the screen if you know it.
- Any pace works: analysis runs in steps of 10 ms of song time, and a late frame moves on by 0.05 s at most.
- Pictures of more than a million pixels draw every other row per frame at 50 Hz and more, all rows in the last one before
  a rest. Boards of more than 30,000 dots move every second frame. For a slower pace call `deck.screen.paint(deck.field, true)`.
- Reduced motion: `dress`, `pose(seed)`, `paint()` once, no tap and no ear. `start` leads back.
- Not one design flashes: over two test songs no more than one jump of a quarter of the board in any second (the limit is three).

## Costs

Milliseconds per frame on the i5-10300H laptop, in colour, on a machine that was building other things (load 11), by
`--time`: the fastest of 60 runs of each of 120 frames after a drop, mean over the frames. The ear costs 0.05, once, whatever the size.

| step + draw | 344x480 | 1600x900 | 320x180 dots, 1920x1080 px |
|---|---|---|---|
| Relief | 0.01 + 0.04 | 0.06 + 0.21 | 0.10 + 0.38 |
| Sheets | 0.01 + 0.04 | 0.01 + 0.08 | 0.04 + 0.13 |
| Overstrike | 0.00 + 0.01 | 0.02 + 0.05 | 0.02 + 0.07 |
| Rooms | 0.01 + 0.02 | 0.01 + 0.06 | 0.07 + 0.25 |
| Recall | 0.01 + 0.03 | 0.04 + 0.09 | 0.06 + 0.19 |
| Strata | 0.01 + 0.01 | 0.02 + 0.03 | 0.03 + 0.08 |
| Waterfall | 0.05 + 0.07 | 0.09 + 0.11 | 0.13 + 0.13 |
| Recorder | 0.02 + 0.05 | 0.05 + 0.11 | 0.08 + 0.16 |

## Instruments

- `figures.blood`: `Field.write`, `Field.number`, `Field.mark`, `wide_of`, `Field.double`, `Field.clear`: figures and units, three by five dots.
- `lens.blood`: `Lens.see(now)` takes the spectrum of the frame's waveform, 11.7 Hz a line up to 6 kHz; `decibels(from, to)` are against
  the loudest 400 ms of the song, `strongest()` is the loudest tone in hertz. `Strikes.fresh` tells new strikes also to boards that skip frames.
- Under 120 columns or 60 rows the figures are dropped. The Recorder's pens set their own range, at least 14 dB; its figures are true.
- Both write a column every 33 ms; the paper runs on in silence and stops with a pause. `Frame.wave_rate` is the pace of the waveform.

Nothing is allocated between `start` and the next `start` (tested). Uploading the pixels is not in here.
To look: `blood build viz.sheet.main -o sheet`, then `./sheet OUT` (`--time`, `--flash`, `--pose`, `--try rock 2`, `--strip 56 rooms`).
Real music: `./sheet OUT --file PCM RGBA FROM TO COUNT` on the window, the right column and the square; `--follow PCM RGBA` writes
light, movement, white and dark dots of every frame. PCM is `ffmpeg -i SONG -ar 48000 -ac 2 -f f32le`, RGBA a raw cover, 300 by 300.
