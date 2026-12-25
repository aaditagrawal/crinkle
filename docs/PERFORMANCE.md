# Performance

Chillifries beside Feishin 1.17.0. Measured on 25 December 2026 from 07:47 to 08:11 on one laptop (Core i5-10300H, 8 threads, Intel UHD
graphics, Fedora 45, on mains) with nothing else running: other programs used 2.3 % of the processor at most. Same server, same account,
same library of 3,251 songs, same window of 1280 x 800, a fresh start for every run, both apps in turn.

    scripts/build-linux.sh && uv run bench/compare.py prepare && uv run bench/compare.py all

Medians. How each number is taken, and what favours which side, is in [bench/README.md](../bench/README.md).

| | Feishin | Chillifries | Times better |
| --- | ---: | ---: | ---: |
| Installed, MB | 599.6 | 12.5 | 48 |
| Cold start to first content, ms | 2987 | 113 | 26 |
| Cold start until settled, ms | 3625 | 194 | 19 |
| Warm start to first content, ms | 2789 | 96 | 29 |
| Warm start until settled, ms | 3335 | 178 | 19 |
| Memory after the start, MB | 487 | 49.3 | 9.9 |
| Memory after a walk through all pages, MB | 494 | 59.1 | 8.4 |
| Graphics memory, MB | 121 | 49.6 | 2.4 |
| Processor at rest, % of one core | 1.88 | 0.015 | 125 |
| Processor playing, visualiser moving, % | 5.8 (has none there) | 4.1 | 1.4 |
| Processor playing, no visualiser, % | 5.8 | 1.1 | 5.1 |
| Scrolling 3,251 songs: frames later than 25 ms, % | 14.8 | 0.3 | 48 |
| Scrolling: 95th percentile frame, ms (60 Hz screen, 16.7 is perfect) | 31.5 | 16.9 | 1.9 |
| Scrolling: processor per frame, ms | 24.6 | 5.1 | 4.8 |
| Page change, first sign of it, ms | 106 | 13.8 | 7.7 |
| Page change, done with covers, ms | 640 | 13.8 | 47 |
| First visit to a page, done, ms | 952 | 48 | 20 |
| Search, first change after a letter, ms | 433 | 31 | 14 |
| Search, done with covers, ms | 566 | 119 | 4.8 |
| Click to sound, song never played before, ms | 408 | 231 | 1.8 |
| Click to sound, song played before, ms | 135 | 5.5 | 25 |
| Seek to sound, ms | 85 to 90 | 71 to 72 | 1.2 |
| Holes in the sound, ms | 0 | 0 | |

Sound is taken from a virtual output, so a real sound card adds its own delay to both.

## Against our own promise

The promise in [DESIGN.md](DESIGN.md) is ten times better wherever our code decides.

**Kept:** start, installed size, processor at rest, page changes, search response, late frames.

**Missed:**

- **Memory:** 8.4 to 9.9 times, not 10. With graphics memory 5.6 times. What is left is mostly the toolkit, the graphics driver and text.
- **Processor while playing:** 5 times without the visualiser, 1.4 times with it. The toolkit draws the whole window again for every
  picture of the visualiser; only a change in the toolkit could avoid that.
- **Processor per frame while scrolling:** 4.8 times.
- **Search until the last cover is there:** 4.8 times. The results stand after 31 ms, covers not seen before come from the server.
- **First sign of a page change:** 7.7 times, which is less than one frame of the screen.

**Not ours alone to decide**, so they have fixed goals instead:

- **Click to sound of a new song under 250 ms:** kept in the median (231), missed in the slowest quarter (over 330). Songs with a big
  picture inside the file wait for it.
- **Click to sound of a known song under 50 ms:** kept.
- **No gaps, no dropouts:** kept in every measured click and seek, and in 40 first songs in a row, half of them on an overloaded machine.

## Other machines and sizes

- **Mac** (M3 Pro, no screen attached to the run): 53 ms from start to the sign-in page; 7.4 % of a core playing with the visualiser.
  Not compared with Feishin.
- **100,000 songs:** usable about 2 s after signing in, 168 MB, and 1.25 ms to build a frame of the song table. Measured on a busy machine.
- **Many scripts at once:** a page of titles in ten scripts takes about 1.5 times as long to build as one in Latin letters.
