# Performance

Crinkle 0.1.0 beside Feishin 1.17.0. Measured on 25 December 2026 from 23:46 to 00:17 on one laptop (Core i5-10300H, 8 threads, Intel UHD
graphics, Fedora 45, on mains) with nothing else running. Crinkle is the package from COPR, as anyone installs it. Same server, same account,
same library of 3,251 songs, same window of 1280 x 800, a fresh start for every run, both apps in turn.

    uv run bench/compare.py prepare && uv run bench/compare.py all

Medians. How each number is taken, and what favours which side, is in [bench/README.md](../bench/README.md).

| | Feishin | Crinkle | Times better |
| --- | ---: | ---: | ---: |
| Installed, MB | 599.6 | 14.0 | 43 |
| Cold start to first content, ms | 3032 | 129 | 24 |
| Cold start until settled, ms | 3687 | 197 | 19 |
| Warm start to first content, ms | 2755 | 107 | 26 |
| Warm start until settled, ms | 3413 | 171 | 20 |
| Memory after the start, MB | 485 | 55.2 | 8.8 |
| Memory after a walk through all pages, MB | 487 | 60.5 | 8.1 |
| Graphics memory, MB | 134 | 53.6 | 2.5 |
| Processor at rest, % of one core | 1.9 | 0.02 | 95 |
| Processor playing, no visualiser, % | 5.9 | 1.2 | 4.9 |
| Processor playing, visualiser moving, % | 5.9 (has none there) | 4.5 | 1.3 |
| The same with the X server's share, % | **6.3** | 9.8 | **0.6** |
| Scrolling 3,251 songs: frames later than 25 ms, % | 12.1 | 0 | |
| Scrolling: 95th percentile frame, ms (62.5 Hz screen, 16.0 is perfect) | 31.5 | 16.9 | 1.9 |
| Scrolling: slowest frame, ms | 51 | 17.7 | 2.9 |
| Scrolling: processor per frame, ms | 27.0 | 4.7 | 5.8 |
| Page change, first sign of it, ms | 103 | 13.1 | 7.8 |
| Page change, done with covers, ms | 647 | 13.1 | 49 |
| First visit to a page, done, ms | 1062 | 39 | 27 |
| Search, first change after a letter, ms | 434 | 30 | 15 |
| Search, done with covers, ms | 582 | 115 | 5.1 |
| Click to sound, song never played before, ms | 455 (349 to 614) | 222 (161 to 380) | 2.1 |
| Click to sound, song played before, ms | 164 | under 10 | |
| Seek to sound, ms | 82 to 88 | 29 to 30 | 2.7 to 3.0 |
| Holes in the sound, ms | 0 | 0 | |

One of Feishin's twenty seeks gave no reading. The brackets hold the middle half of twenty clicks: they overlap, because most of that time is the
server's, and in rehearsals the same evening either app came out ahead. Sound is taken from a virtual output, so a real sound card adds its own
delay to both.

**The redesign cost little.** Against the old look, measured the same morning: start 107 ms instead of 95, memory after the start 55 MB instead
of 52.5, installed 14 MB instead of 12.5 (three typefaces). Page changes, search and scrolling are as they were. The bench changed in between,
so small differences mean nothing.

## Against our own promise

The promise in [DESIGN.md](DESIGN.md) is ten times better wherever our code decides.

**Kept:** start, installed size, processor at rest, page changes until done, search response, late frames.

**Missed:**

- **Processor with the visualiser moving:** worse than Feishin once the X server's work of showing the pictures is counted, 9.8 to 6.3 % of a core.
  The toolkit draws and hands over the whole window for every picture; only a change in the toolkit could avoid that. Feishin shows no visualiser on
  that page. Without the visualiser Crinkle needs 1.5 % with the X server, Feishin 6.3 %.
- **Memory:** 8 to 9 times, and 5.4 with graphics memory. What is left is mostly the toolkit, the graphics driver and text.
- **Processor while playing without the visualiser:** 4.9 times.
- **Processor per frame while scrolling:** 5.8 times.
- **Search until the last cover is there:** 5.1 times. The results stand after 30 ms, covers not seen before come from the server.
- **First sign of a page change:** 7.8 times, which is less than one frame of the screen.

**Not ours alone to decide**, so they have fixed goals instead:

- **Click to sound of a new song under 250 ms:** kept in the median, 222, but not in every click.
- **Click to sound of a known song under 50 ms:** kept.
- **No gaps, no dropouts:** kept in every measured click and seek.

## Other machines and sizes

Measured before the redesign and not repeated.

- **Mac** (M3 Pro, no screen attached to the run): 53 ms from start to the sign-in page; 7.4 % of a core playing with the visualiser.
  Not compared with Feishin.
- **100,000 songs:** usable about 2 s after signing in, 168 MB, and 1.25 ms to build a frame of the song table. Measured on a busy machine.
- **Many scripts at once:** a page of titles in ten scripts takes about 1.5 times as long to build as one in Latin letters.

## Visualiser calibration

Separate from the playback benchmarks above. On 26 December 2026 the Linux spectrum readout matched
the input frequency and level, rounded to whole Hz and dBFS, on all 276 steady stereo sine cases and all
156 additional checks near the edges and crossovers. Both sweeps also passed on Apple silicon.
These are checks of digital tones. With several instruments playing, the highest spectral peak may be a
harmonic or change rapidly. It does not identify a unique musical note or measure room loudness.

Run `blood test viz --timeout 150` with Blood 0.0.22. [The tests](../viz/meter_tests.blood) generate the
samples in memory and check the display as well as the underlying readings to 0.1 Hz and 0.1 dB.
See [the meter definitions](interfaces/viz.md#reading-the-meters) for levels and analysis windows.
