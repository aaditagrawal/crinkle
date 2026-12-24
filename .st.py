p="docs/ACCEPTANCE.md"; s=open(p).read()
mark="## What the checks decide\n"; assert s.count(mark)==1 and "## Where they stand" not in s
sec='''## Where they stand

As of 25 December 2026, for what the player without a window decides (`core` with `nav`, `sound` and `store`, against `mock`). **holds**: a script or
test asked just this and it passed. **part**: what is named passed, the rest is open. Checks not listed were not decided here.
Trials: `SOAK=… MOCK=… core/soak.sh OUT NAME:@TRIAL:SEED`; faults: `core/soak.sh OUT NAME:kind+kind:SEED`. The place in a song is what the player says, against a clock, with
the sound going nowhere: samples are compared only in `blood test sound`.

| # | State | By |
| ---: | --- | --- |
| 1 | part | Random commands in three kinds of weather with `Mind.fault` after each step (`blood test core`). The app is not in it. |
| 2 | part | 10 and 14 minutes of random clicks with all 16 faults coming and going, without a window: no crash, hang or growth. Not 8 hours. |
| 3 | part | Fault `field` (left out, null, empty, other type, other number) while playing; every field in `blood test nav`. Not what is drawn. |
| 6 | part | One song of every kind sounds for its whole length (@shapes); every sample in `blood test sound`. Not 30 songs through the whole core into a capture. |
| 7 | holds | @cut: at 1, 50 and 99%, away for 1, 5 and 12 s; never marked, never cut short. 30 s away was not run. |
| 8 | holds | @bad: 404, 403, missing file, error 70, HTML, empty file, noise, 500, a good song between each. The next begins within 2 s of the mark. An empty file takes up to 13 s of tries, which is silence only when the song was not fetched ahead. |
| 9 | holds | @shapes: no length, too long, too short. |
| 10 | part | @shapes: 16/44.1 to 24/192, mono, WAV, and MP3 through the server. 32 bit, 5.1, AAC, ALAC, Opus and Vorbis are not in the mock. |
| 12 | holds | @start: 500, 502, 503, 429, HTML, refused, silent, a redirect, an error in a 200. Library from the disk in 8 to 17 ms, session kept, no song marked, well again by itself. |
| 13 | part | @renew: three times under covers, sync, star and skip. Not overnight. |
| 14 | part | @names: trailing slash, sub-path, port, spaces, signs, Cyrillic, Japanese, `null`. No scheme only in `blood test nav`; IPv6 not at all. |
| 15 | holds | @locks: 0 through start, wake, renewal and 100 covers, 1 for one wrong password. |
| 22 | part | Random edits, skips and shuffles, in the tests and in every run. The last 200 ms of a song were not aimed at. |
| 24 | holds | Every quiet run ends in songs the player chose; also in `blood test core`. |
| 26 | part | No answer with words or bars for another song than the one that plays, in every run since this was checked. Not what is drawn. |
| 29 | part | @start as in 12, and earlier without any network. Not the frame, not the case of a LAN without internet. |
| 32 | part | @files: each file the player writes emptied, halved and with flipped bytes; more in `blood test store`. No read-only folder with the whole player. |
| 39 | part | @plays, and all of thousands of simulated lives. Once in all random runs a song of 1 s heard whole was not counted; not explained. |
| 40 | part | Answers to plays lost, late or refused, and the player killed with -9 five to eight times: each play that was counted is on the server once. Not 20 songs offline in one go. |
| 43 | part | The core is gone 0.2 s after `Quit` at the latest, with every fault. Not the keys, not a stuck device. |
| 45 | part | 200,000 songs: plays, edits and syncs; 430 MB with the test's own books, which is far too much for the target. |
| 48 | holds | @seek, original and converted, at 400 kB/s: 5 targets, back, 20 presses, paused, past the end. Within 50 ms by the clock; to the sample in `blood test sound`. |
| 58 | part | 10 minutes: flat after the first three to seven, 42 MB when only listening, 52 MB with random clicks and two malloc arenas, 81 MB with glibc's own choice. |
| 59 | part | kill -9 at random moments, over 500 times: same queue but for an edit of the last 0.3 s, same place but for a seek of the last 0.5 s. Before 05:17 the place could be written into the older list; fixed, then 60 kills and `blood test core` with the check for it. Power loss only in `blood test store`. |

'''
s=s.replace(mark,sec+mark); open(p,"w").write(s)
