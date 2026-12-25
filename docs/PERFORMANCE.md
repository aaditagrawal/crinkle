# Performance

**These figures are from the look before the redesign of 25 December 2026, 13:00. The comparison has not been run again since.** Of the new
look only `app/bench.blood` has been run: page switch 0.5 ms (99th percentile 0.6), building a frame 0.55 ms without an allocation, a
whole turn with type and graphics card at double density 10.7 ms (99th percentile 12.1), the same at 100,000 songs.

Crinkle beside Feishin 1.17.0. Measured on 25 December 2026 from 09:10 to 09:35 on one laptop (Core i5-10300H, 8 threads, Intel UHD
graphics, Fedora 45, on mains) with nothing else running: other programs used 0.8 % of the processor at most while anything was timed. Same server, same account,
same library of 3,251 songs, same window of 1280 x 800, a fresh start for every run, both apps in turn.

    scripts/build-linux.sh && uv run bench/compare.py prepare && uv run bench/compare.py all

Medians. How each number is taken, and what favours which side, is in [bench/README.md](../bench/README.md).

| | Feishin | Crinkle | Times better |
| --- | ---: | ---: | ---: |
| Installed, MB | 599.6 | 12.5 | 48 |
| Cold start to first content, ms | 2979 | 110 | 27 |
| Cold start until settled, ms | 3707 | 191 | 19 |
| Warm start to first content, ms | 2794 | 95 | 29 |
| Warm start until settled, ms | 3422 | 175 | 20 |
| Memory after the start, MB | 492 | 52.5 | 9.4 |
| Memory after a walk through all pages, MB | 493 | 63.9 | 7.7 |
| Graphics memory, MB | 118 | 51.5 | 2.3 |
| Processor at rest, % of one core | 1.89 | 0.015 | 126 |
| Processor playing, visualiser moving, % | 5.7 (has none there) | 4.0 | 1.4 |
| Processor playing, no visualiser, % | 5.7 | 1.3 | 4.3 |
| Scrolling 3,251 songs: frames later than 25 ms, % | 12.9 | 0 | |
| Scrolling: 95th percentile frame, ms (60 Hz screen, 16.7 is perfect) | 31.4 | 16.9 | 1.9 |
| Scrolling: slowest frame, ms | 44 | 17.4 | 2.6 |
| Scrolling: processor per frame, ms | 27.7 | 5.3 | 5.2 |
| Page change, first sign of it, ms | 106 | 13.2 | 8.0 |
| Page change, done with covers, ms | 598 | 13.2 | 45 |
| First visit to a page, done, ms | 938 | 41 | 23 |
| Search, first change after a letter, ms | 433 | 30 | 15 |
| Search, done with covers, ms | 698 | 106 | 6.6 |
| Click to sound, song never played before, ms | 390 | 259 | 1.5 |
| Click to sound, song played before, ms | 146 | 6.2 | 24 |
| Seek to sound, ms | 80 to 84 | 30 | 2.7 |
| Holes in the sound, ms | 0 | 0 | |

Sound is taken from a virtual output, so a real sound card adds its own delay to both.

## Against our own promise

The promise in [DESIGN.md](DESIGN.md) is ten times better wherever our code decides.

**Kept:** start, installed size, processor at rest, page changes, search response, late frames.

**Missed:**

- **Memory:** 7.7 to 9.4 times, not 10. With graphics memory 5.3 times. What is left is mostly the toolkit, the graphics driver and text.
- **Processor while playing:** 4.3 times without the visualiser, 1.4 times with it. The toolkit draws the whole window again for every
  picture of the visualiser; only a change in the toolkit could avoid that.
- **Processor per frame while scrolling:** 5.2 times.
- **Search until the last cover is there:** 6.6 times. The results stand after 30 ms, covers not seen before come from the server.
- **First sign of a page change:** 8 times, which is less than one frame of the screen.

**Not ours alone to decide**, so they have fixed goals instead:

- **Click to sound of a new song under 250 ms:** just missed. 259 in the median of this run, 231 in one before it; the ten clicks lay
  between 116 and 428, so the server's mood decides more than we do. On slow lines the cover inside a file is jumped over: 840 to 215 ms
  against a stand-in server at 9.6 Mbit/s.
- **Click to sound of a known song under 50 ms:** kept.
- **No gaps, no dropouts:** kept in every measured click and seek, and in 40 first songs in a row, half of them on an overloaded machine.

## Other machines and sizes

- **Mac** (M3 Pro, no screen attached to the run): 53 ms from start to the sign-in page; 7.4 % of a core playing with the visualiser.
  Not compared with Feishin.
- **100,000 songs:** usable about 2 s after signing in, 168 MB, and 1.25 ms to build a frame of the song table. Measured on a busy machine.
- **Many scripts at once:** a page of titles in ten scripts takes about 1.5 times as long to build as one in Latin letters.
