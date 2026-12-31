# sound

FLAC and WAV from a stream of bytes to the speakers: ALSA (PipeWire and PulseAudio answer as `default`) or AudioToolbox. `core` owns it.

```blood
Dep { name: "sound", allow_ffi: true, caps: [.Clock, .Scheduler] }        // in your package.blood
provide { std.sys.Host, std.tasks.Tasks = std.tasks.PoolTasks, sound.AlsaSys, sound.QueueSys } { .. }   // in main; both, on every OS
```

## Engine and Deck
```blood
pub struct EngineOptions { pub output: Output = .System { device: "default" }, pub ring_frames: u64 = 524288, pub buffer_ms: u64 = 120 }
pub enum Output { System { device: str }, Null, Memory { frames: u64 } }
Engine.new(move options: EngineOptions = EngineOptions {}) -> (Engine, Deck)
Engine.run(move e: Engine)  needs { std.tasks.Tasks, AlsaSys, QueueSys }  // blocks until Deck.quit: fork it
Engine.discard(move e: Engine)                                            // one that was never run

Deck.share(d) -> Deck        Deck.close(move d)        Deck.quit(d)       // quit: fades out, `run` returns within 0.2 s
Deck.load(d, move track: Track) -> u64                                    // replaces everything; answers the generation
Deck.swap(d, move track: Track, play: bool) -> u64                        // `load`, then play or pause; nothing of the old song is heard on the way
Deck.enqueue(d, move track: Track) -> u64                                 // what follows, gapless; replaces the earlier one
Deck.unqueue(d)              Deck.stop(d)              Deck.seek(d, ms: u64)
Deck.play(d)                 Deck.pause(d)             Deck.is_playing(d) -> bool
Deck.set_volume(d, level: f32)                                            // 0..1, amplitude is its cube
pub enum Spatial { Off, Auto, Speakers, Headphones }
Deck.set_spatial(d, mode: Spatial)                                        // local output, default Off
Spatial.code(mode) -> u32                Spatial.from_code(code: u32) -> Spatial
Deck.status(d) -> Status                                                  // no lock, no allocation: every frame if you like
Deck.next_event(d, ms: u64) -> Option<Event>                              // waits; None also when the engine is gone
Deck.bars(d, key: u64, mut out: Vec<Bar>) -> bool                         // waveform so far of the last four songs
Deck.tap(d) -> Tap                                                        // the samples that are heard now: see Tap
```

`Engine` and `Deck` are linear. A linear value cannot be captured by `fork`: send it through a `std.sync.Channel` and take it
out with `try_recv()` inside the fork. Every thread that controls the engine gets its own `deck.share()`.

```blood
pub linear struct Track
Track.new(key: u64, move source: Source, options: TrackOptions = TrackOptions {}) -> Track        Track.close(move t)
pub struct TrackOptions { pub gain_db: Option<f32>, pub peak: Option<f32>, pub begin_ms: u64 = 0, pub from_ms: u64 = 0,
    pub original_channels: u8 = 0 }
```

- `key` is yours and not 0. `gain_db`/`peak` are ReplayGain; a positive gain without a peak is not applied, and the peak never
  passes full scale. The gain is fixed when the song is loaded.
- `begin_ms`: the source starts there (`timeOffset` of a transcode). Positions stay those of the whole song.
- `from_ms`: start playing there. Prefer it to `load` followed by `seek`: nothing of the beginning can slip out.
- `original_channels` is the source channel count if known. Zero leaves the decision to the decoder. A known mono or
  multichannel source bypasses spatial processing even if it arrives as a stereo transcode.

## Spatial stereo

Off leaves the normal path bit-exact at full volume. Auto follows an explicit speaker or headphone terminal on
the Mac's single output stream. The decoder thread checks the route during playback. ALSA and ambiguous or missing
terminal information use the gentle Auto setting. Manual choices ignore the route.

For stereo, the player separates the centre `M = (L + R) / 2` and side `S = (L - R) / 2`. It takes the high
residual of two successive one-pole filters on S, each with `k = 1 - exp(-2π × 320 / rate)`. A first-order
all-pass gives `y = prior + 0.60 × high`, then `prior = high - 0.60 × y`. The extra side is
`width × high + phase × (y - high)`.

| Output | Width | Phase |
| --- | ---: | ---: |
| Auto, type unknown | 0.21 | 0.20 |
| Speakers | 0.32 | 0.16 |
| Headphones | 0.16 | 0.36 |

Both gains move linearly from their current values over 25 ms. A seek, rate change or non-stereo source clears
the filter history. The new side is limited to the headroom around M on both sides of signed 32-bit PCM.
Scaling the change once and adding it with opposite signs preserves the exact dry channel sum through volume
changes and fades. No frames are delayed or inserted.

The decoder publishes one bit per ring frame to distinguish stereo from the existing downmix. Devices that
can rewind reserve one extra buffer at open for the side changes before volume. A skip can then fade the same
samples even across a change of source or setting. The original ring, waveform and cached file stay unchanged.

## Status and events
```blood
pub enum Phase { Idle, Loading, Playing, Paused, Starved, Ended, NoDevice }
pub struct Status { pub phase, pub key: u64, pub generation: u64, pub position: u64, pub position_ms: u64, pub buffered_ms: u64,
    pub length_ms: u64, pub rate: u32, pub channels: u8, pub bits: u8, pub xruns: u32, pub bars_version: u32 }
pub enum Event { Started { key, generation }, Ended { key, generation }, Starved { key, generation }, Recovered { key, generation },
    Failed { key, generation, fault: Fault }, SeekRefused { key, generation, ms }, DeviceLost, DeviceBack, DeviceLeft }
pub enum Fault { NotAudio, Unsupported, Damaged, Refused { code: u32 } }
```

- `position` is what the listener hears: the device's delay is taken off, and it runs on smoothly between device updates.
  After `load` and `seek` the status shows the new place within about a millisecond, before it can be heard.
- `length_ms` is what the file says. For a transcode it is an estimate: show the library's length.
- `Started` and `Ended` are sent when they are heard. A song replaced by `load` or `stop` gets no `Ended`. After the last
  song the phase stays `Ended`; `seek` plays it again, to a second `Ended`. A song sought past its end before it was heard,
  or loaded with `from_ms` past it, gives `Ended` without `Started`.
- Every `load` and `enqueue` has a new, larger generation; a seek keeps it. Ignore events whose generation you did not ask for.
- `Failed` for an enqueued song comes as soon as its first bytes show it, while the current song still plays: enqueue another.
  If you do not, the engine goes on without it. When a song breaks later, what came is played and `Failed` replaces `Ended`.
- `Unsupported` is also a rate outside 2 to 768 kHz: such a head is damaged, and no device would open for it.
- `SeekRefused`: the source is not seekable and the place is not held. The music goes on; load anew with `timeOffset`.
- `DeviceLeft`, on the Mac: headphones or speakers went away while they played and the system goes on from others. Core pauses. On Linux
  WirePlumber pauses the player over MPRIS when the output it plays on is removed.
- `DeviceLost`: the engine keeps its place and tries again twice a second.
- One channel of 256 events: one thread should take them, and events are dropped if nobody does.

## Source and Feed: where the bytes come from
```blood
pub struct SourceOptions { pub total: Option<u64> = .None, pub seekable: bool = true, pub window: u64 = 32 MiB }
Source.open(options: SourceOptions = SourceOptions {}) -> (Feed, Source)  // Source goes into the Track, Feed to a worker
Source.from_bytes(move bytes: Vec<u8>) -> Source                          // a whole file; no feed
Source.close(move s)                                                      // only when no Track took it
pub struct Order { pub from: u64, pub id: u64 }                           // "bytes from offset `from`, please"
Feed.next(f) -> Option<Order>            Feed.next_within(f, ms) -> Option<Order>       Feed.is_over(f) -> bool
Feed.size(f, order, total: u64)          Feed.begins_at(f, order, at: u64)
Feed.push(f, order, bytes: [u8]) -> Pushed                                // Taken | Stale (ask next again) | Closed (stop)
Feed.done(f, order)     Feed.lost(f, order)     Feed.refuse(f, code: u32)     Feed.close(move f)
```

The worker's loop: `next` waits for an order; request `Range: bytes=<from>-`; `size` when the response tells the length;
`push` each chunk; then `done`, or `lost` when the transfer broke. `None` from `next` ends the worker.

- `push` waits while the window is full, which slows the download to the music's speed. A seek, skip or stop ends the wait.
  A file that fits the window is kept whole: every later seek needs no network.
- `lost` makes `next` answer again at once, from the first missing byte: back off yourself.
- The server ignored the range and sent the file from 0: `begins_at(order, 0)`, then push it all.
- No length at all (transcode): just `done` at the end. With a known length, `done` too early counts as `lost`.
- `Feed.unread(f) -> u64`: bytes that came and were not read yet, for a worker that fetches for others while the engine has enough.
- `Feed.leap(f, bytes)`: how many bytes come in the time a new request takes. A longer stretch without music, a cover mostly, is then jumped
  over: `push` answers `Stale` and the next order begins behind it. A megabyte unless told, and never more. Only for a server that gives ranges.
- An error page needs no care: it fails as `NotAudio`. For a 404 or 403 call `refuse(code)`: `Failed { Refused { code } }`.
- Closing a feed without `done` or `refuse` leaves the song starving for ever.
- A song starts with 0.15 s decoded beyond the output's buffer. Run dry, it goes on with 0.4 s, and with twice as much each time it
  happens again in the same song, up to 2 s.
- With the 4 MB ring a song is decoded 8.9 s ahead at 44.1 kHz and 2 s at 192 kHz: have the next song's first bytes by then.
## Waveforms
```blood
pub const BARS: u64 = 512
pub struct Bar { pub peak: f32, pub body: f32 }                           // loudest sample and RMS, 0..1
waveform(size: u64, read: (u64, u64, mut std.bytes.Bytes) -> ()) -> Vec<Bar>  fails { Fault }   // whole file, in a worker;
                                                                          // read(from, len, buf) appends a piece, 1 MB is held
```

`body` is what looks like the song; peaks of modern masters are 1 nearly everywhere. `status.bars_version` changes when more was
drawn. Buckets not decoded yet are 0. A song whose length is unknown draws nothing.

```blood
flac_ms(head: [u8], tail: [u8], size: u64) -> Option<u64>                 // how long the music really is, from the first 42 bytes and the last 256 KB
```

## Tap: the samples that are heard now, for the visualisers
```blood
pub linear struct Tap        Tap.share(t) -> Tap        Tap.close(move t)
Tap.read(mut t) -> Passage                                                // never waits; once a frame
Tap.samples(t) -> [f32]                                                   // of the last passage: left, right, .. 1 is full scale
pub struct Passage { pub phase: Phase, pub link: Link, pub key: u64, pub generation: u64, pub rate: u32, pub now: f64, pub first: u64, pub frames: u64 }
pub enum Link { Follows, Jumped, Song }        Passage.start(p) -> f64    // time of the first sample; `now` is what is heard. Seconds
```

- A passage holds what this tap was not given yet, up to 0.12 s in front of the listener, of one song at that song's rate, with
  ReplayGain but before spatial stereo, volume and fades. The frames between two songs come at the change: the new song from its first one.
- `Follows`: joins the last one without a gap. `Jumped`: a seek, or a reader more than 0.25 s late lost some. `Song`: another song,
  or none (`key` 0). Pause, loading, starving and the end are `phase`; `frames` is often 0 then, and `rate` 0 while loading.
- `core`, in `open`: put `deck.tap()` into a `Channel<sound.Tap>` of 1, as with the decks; `Core.tap(c) -> Option<sound.Tap>` takes it out.
- `app` keeps that one unread for its life. Picture opens: `let t = home.share()`; every frame as below; picture closes: `t.close()`.

```blood
let p = t.read()
if p.link is .Song { deck.start(seed, length); ear.start(length) }
if p.frames > 0 {                                                         // whatever the phase: they are not given again
    if p.rate != ear.rate { ear = viz.Ear.open(p.rate) catch { _ => return }; ear.start(length) }
    if !(p.link is .Follows) { ear.seek(p.start()) }
    ear.push(t.samples())
}
if p.phase is .Playing { ear.look(p.now) } else { ear.rest(dt) }
```

- How it is safe: a tap only looks at the ring. The decoder thread always leaves the last quarter behind the output thread alone,
  and after its copy the tap checks that nothing it copied was overwritten or taken back, else it tries again. No thread of
  the engine knows of taps: with or without one they run the same instructions.
- Cost, measured over 55 s of Null at 44.1 kHz: decoder 0.08 % and output 0.10 % of a core, both with a reader, without one and
  before there were taps. A read at 60 a second takes 5 µs. A tap's buffer is 131 KB at 44.1 kHz, 568 KB at 192 kHz, made by the first
  read that has samples.
- The soak: `CRINKLE_SOAK=60 blood test sound/ -k "60 calls" --show-output`: 0 underruns, 0 allocations in any thread.
## Threads and costs
- `run` makes its caller the decoder thread and forks the output thread, which takes one `PoolTasks` slot while music plays. It
  reads from a lock-free ring and processes samples without locks, allocation or I/O. With 16 spinning pool jobs, a song still started after 113 ms.
- A device change of rate (44.1 to 96 kHz) reopens the device between songs; equal rates join sample to sample.
- Pause, seek and skip fade over 12 ms. A pause is heard after the device buffer, about 120 ms. A seek or skip takes back what the
  device has not played yet, all but a fifth of the buffer with the fade in it, so it is heard after about 30 ms; where the device can't take frames
  back, after the whole buffer. The buffer doubles up to 500 ms after two underruns; the frames written last go
  to the new one, so none is lost. The device closes after 20 s of silence.
- On a Mac the buffer is half of `buffer_ms`. A seek or skip fades out in the queue itself (8 ms), empties it and goes on in the
  same queue, which is heard after about 27 ms. The queue of another rate opens beside the old one, 80 to 420 ms the first time;
  up to three stay open without sound while music plays, so going back to a rate costs no more than any skip.
- Playing through PipeWire: 0.7 % of one core at 16/44.1 and at 24/96. Memory: 4 MB ring (Crinkle asks for 2, 4.5 s ahead), plus the source windows,
  which are taken in 256 KB pieces that go back to the system when read past. A paused player whose bytes are all there wakes nothing.

## For tests
`Output.Memory` takes frames as fast as they are decoded: `Deck.captured(d, from: u64 = 0) -> Vec<i32>` (left, right, .. filling
32 bits), `Deck.allow(d, frames)` stops it at a frame. It outruns any clock, so hold it with `allow` before you check a status.
`Output.Null` plays in real time to nobody. `Deck.unplug(d, gone: bool)` takes either device away. Tests that use a feed must
provide a real service (`std.sys.Clock.Live` and call it), or `blood test` runs them on its slow VM.
