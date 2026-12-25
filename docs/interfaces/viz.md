# viz

Sound in, dots out. Pure: no I/O, no clock, no random, nothing `needs` a capability; times and seeds are arguments. Two parts: an
`Ear`, which knows what the music does at a moment, and a `Deck`, one design with its board of dots and its pixels.
From another package write every name in full: `viz.Deck.open(..)`, `viz.KINDS`.

## Designs, in the order of the key

| `Kind` | The idea | Made from |
|---|---|---|
| `Spectrum` | Up to 64 bands with a falling cap on each. The numbers above the bars show the strongest spectral peak and its level. | song, two cover colours |
| `Scope` | The waveform, a slower bass trace, the strongest frequency and the recent sample peak. | song, one cover colour |
| `Waterfall` | A spectrogram with time running to the left. The standing spectrum and strongest frequency sit on the right. | song |
| `Recorder` | A strip chart of treble, voice, bass and overall levels relative to the loudest part heard. | song |
| `Phase` | A stereo trace, correlation from −1 to +1 and each channel's level. The trace has a variable gain so quiet passages remain visible. | song |
| `Network` | The circle of fifths, connections between simultaneous notes and an estimated chord. | song |
| `Tide` | The last few seconds of frequency and stereo information form a moving landscape. | song, cover colours |
| `Globe` | A rotating field with bass at the south pole and a ring for each kick. | song, cover colours |

## Reading the meters

The audio tap follows ReplayGain and precedes volume and fades. The numbers describe that digital signal.
They cannot tell you how loud the room is. The steady illustration used for reduced motion or before the first
sample hides the live readouts. Pausing a running design freezes its last frame and dims it.

- Every 10 ms the analyser reuses three 1,024-point Hann transforms. It combines both channels by power,
  estimates the strongest peak between bins, and accounts for the analysis filters and window response.
  The range is 32 Hz to 16 kHz, limited by the sample rate. The display updates five times a second and
  suppresses frequencies below the −90 dBFS threshold. The bars have separate smoothing and peak holds.
- A full-scale sine in both channels reads 0 dBFS on Spectrum. The same sine on just one side reads −3 dBFS.
  Opposite polarity keeps the same power. A chord or noise can have several competing peaks. The readout
  can switch between them and need not be the fundamental of the note being sung.
- Scope reports sample peaks. Phase uses per-channel mean squares and cross products over about 40 ms
  of the analysis stream before the waveform is reduced for drawing. Its levels use a full-scale sine as reference.
- `blood test viz --timeout 150` includes [the calibration sweeps](../../viz/meter_tests.blood).
  One covers 23 tones at 44.1, 48, 96 and 192 kHz, each at 0, −20 and −60 dBFS. Another checks
  39 tones per rate near the edges and the 400 Hz and 2.5 kHz crossovers. They drive the real meter
  at 60 frames per second with 120 ms of audio ahead. Tests also cover silence, a seek, two tones,
  inverted channels, one-sided audio and a partial input block.

## Calls

```blood
pub enum Kind { Spectrum, Scope, Waterfall, Recorder, Phase, Network, Tide, Globe }  pub const KINDS: [Kind; 8]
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

- `Deck.open` takes a whole number of pixels for a dot, the closest to the pitch, and as many dots as then fit.
- `deck.screen` has `pixels` (tight RGBA, sRGB, straight alpha, clear between the dots), `width`, `height`: hand them to
  `w.replace_image`. Show the image `deck.wide` by `deck.tall` points large, in the middle of its place; the ground shows through.
- `deck.screen.marks` says what the last `paint` changed: a number for each row of squares of `PATCH` (5) cells, a bit for each square from
  the left. It may name too much, never too little. A `pane` shows only that.
- `seed` is the song's own number: the same song always looks the same. Two boards of one song need only one ear.
- A design is chosen by opening another `Deck`; the ear goes on.
- `Frame.db` and `top` drive the animated bars. `tone_hz` and `tone_db` describe one peak. `pitch()` rounds to
  whole Hz for display. `wave_l` and `wave_r` have 512 points. `wave_db` is the sample peak. When `sampled`,
  `left_power`, `right_power` and `cross_power` carry the broadband channel statistics.
- `field.glow = true` lets dots with more than half light shine into their gaps. `Field.figure`, `signs` and `reads` write figures.
- `Deck.of(kind, cols, rows, cell, seed, length)` makes a board of so many dots, 8 by 8 up to 320 by 180. `open` picks the pitch.
- `Cover.from_rgba` with a broken size gives `Cover.none()`, an even grey slope. 100 to 300 pixels a side are plenty.

## Quiet and loud

Judged on five real songs (dense and loud, soft piano, beats, voice, a film score with long quiet stretches), tested on made-up ones.

- A soft passage keeps light and movement: the scale of the spectrum follows the song by about a dB a second, its figures with it, and
  the scope opens its height, not all the way.
- A strike shows within two pictures on every design. In silence nothing moves.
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
- Not one design flashes: over two test songs never more than a tenth of the dots change at once (a flash is a quarter of them, three times in a second).

## Costs

Milliseconds per frame on the i5-10300H laptop, in colour, on a machine that was building other things (load 12), by
`--time`: the fastest of 30 runs of each of 120 frames after a drop, mean over the frames. The ear costs 0.06 to 0.1, once, whatever the size.

| step + draw | 344x480 | 1600x900 | 320x180 dots, 1920x1080 px |
|---|---|---|---|
| Spectrum | 0.02 + 0.02 | 0.09 + 0.11 | 0.08 + 0.21 |
| Scope | 0.04 + 0.05 | 0.13 + 0.14 | 0.15 + 0.26 |
| Waterfall | 0.05 + 0.07 | 0.09 + 0.11 | 0.13 + 0.13 |
| Recorder | 0.02 + 0.05 | 0.05 + 0.11 | 0.08 + 0.16 |
## Instruments
- `figures.blood`: `Field.write`, `Field.number`, `Field.mark`, `wide_of`, `Field.double`, `Field.clear`: figures and units, three by five dots.
- `lens.blood`: `Lens.see(now)` takes the spectrum of the frame's waveform, 11.7 Hz a line up to 6 kHz; `decibels(from, to)` are against
  the loudest 400 ms of the song, `strongest()` is the loudest tone in hertz. `Strikes.fresh` tells new strikes also to boards that skip frames.
- Under 120 columns or 60 rows the figures are dropped. The Recorder's pens set their own range, at least 14 dB; its figures are true.
- Both write a column every 33 ms; the paper runs on in silence and stops with a pause. `Frame.wave_rate` is the pace of the waveform.

Nothing is allocated between `start` and the next `start` (tested). Uploading the pixels is not in here.
To look: `blood build viz.sheet.main -o sheet`, then `./sheet OUT` (`--time`, `--flash`, `--pose`, `--try rock 2`, `--strip 56 scope`).
Real music: `./sheet OUT --file PCM RGBA FROM TO COUNT` on the window, the right column and the square; `--follow PCM RGBA` writes
light, movement, white and dark dots of every frame. PCM is `ffmpeg -i SONG -ar 48000 -ac 2 -f f32le`, RGBA a raw cover, 300 by 300.
