# Feishin and Crinkle, side by side

One command, on an idle machine on mains power, with nobody touching it (about 32 minutes). `BENCH_SERVER`, `BENCH_USER` and `BENCH_PASSWORD` must be set:

    scripts/build-linux.sh && uv run bench/compare.py prepare && uv run bench/compare.py all

That measures `build/crinkle-linux`; `BENCH_CRINKLE=/path/to/bin/crinkle` names another build. "Installed size" counts the whole
tree of `bin` and `share`, or else the program's folder.

`all` waits up to 20 minutes for the load to fall to 1.5 and gives up otherwise. It writes every raw sample to `bench/results/DATE.jsonl` and ends with a table of
medians. `uv run bench/compare.py report FILE` prints that table again. `prepare` is needed once, and again after either app changed how it stores things.
One scenario alone: `uv run bench/compare.py click --app feishin`. Each takes about a minute per app (`click` and `cpu` up to 90 s)
and prints one line of JSON: raw samples, median, quartiles, extremes, how many samples are missing, how busy the machine was, and
how busy others kept it in the 2 s before (`others_busy_percent`; above 15 the table says so).
Only one bench runs at a time, because they share the profiles.
A failed scenario prints `failed` and why; a sample that never came is counted as missing, not left out in silence.
On a busy machine `all --anyway --once` rehearses everything in 17 minutes; its files are named `rehearsal-` and say so in the table.

Needs `Xvnc`, `openbox`, `pipewire`, `wireplumber`, `pipewire-pulse`, `dbus-daemon`, `ffmpeg`, `fincore`, `busctl` and Feishin 1.17.0 unpacked and
signed in at `~/.local/share/chillifries-toolchain/feishin` (`BENCH_FEISHIN` for another place). `BENCH_SERVER`, `BENCH_USER` and
`BENCH_PASSWORD` must name the server and the account for our side; Feishin stays on the one its profile is signed in to.

## The stage

Every scenario gets its own X screen (1280 x 800, on the real GPU, 62.5 Hz: Xvnc is asked for 60 and counts whole
milliseconds), message bus, runtime folder and sound server, and takes them down
again. The sound server knows no hardware: its one output is a null sink, so nothing can reach the speakers. Both apps get the
same window size, the same server and account, and a copy of the same prepared profile. Every run starts them anew.
Both were left with a paused song of the test album in the player. So Crinkle has its side column, as on any day but the first, and nothing in it
moves until music plays: Up next, and under it the visualiser. The *page area* is what lies between the rail and that column, 648 x 644 points,
and in Feishin the page under its two bars, 870 x 570.

## What is measured

| Scenario | From | To | Runs in `all` |
| --- | --- | --- | --- |
| `size` | | Everything the app installs, without the libraries a Linux desktop already has | 1 |
| `cold` | Process start, after the app's files and profile left the page cache | `first_content`: more than 2 % of the screen shows something. `settled`: the last change of more than 2 %. `server_answer`: one round trip to the server just before, on an open line | 5 starts |
| `warm` | The same with the files in memory | same | 5 starts |
| `memory` | | PSS plus swapped pages of all processes, after the same walk: albums, artists, songs, an album, home. `gpu_mb` is what the apps got from the graphics driver, which PSS leaves out; without a graphics card of its own the machine pays for both, so look at `pss_and_gpu_mb` | 3 |
| `cpu` | | Share of one core on the home page after that walk, silent, playing, and playing without the visualiser Crinkle shows beside the page (Feishin shows none there, so its number stands in both rows), windows of 4 s. Counted by the kernel for the control group, so helpers and dead processes are in. `screen_server`: what the X server used in the same windows to show the app's pictures, to 0.25 % | 4 windows each |
| `scroll` | The wheel, turned so that the full song list moves 10,000 points a second, to its end | Time between frames that reached the screen; share later than 25 ms; CPU per frame; `content_complete_after_stop`: from the last move of the list to the last cover, to 20 ms | 3 passes |
| `pages` | Click on a page's name | `changed`: the page area first differs. `done`: it has reached its final picture, covers included, and then stood still for a second. First visits apart | 5 laps of 4 pages |
| `search` | Last letter of a word, with the results for the letters before it on screen | same two moments in the result area, with the pointer out of it | 6 words |
| `click` | Press on a song row (Feishin: second press of its double click) | The clicked song's first sample above -80 dBFS at the null sink. `uncached`: song never fetched, listened for up to 10 s. `cached`: same songs again. `wrong_sound_before`: other sound between click and song. `dropouts`: silence in its first 3.5 s that the file doesn't have, a swallowed beginning included. `server_answer` as in `cold`, before each uncached click | 4 x 5 songs, each twice |
| `seek` | Click in the seek bar while playing | First sound from the new place, to 2 ms. `landed_off_by_s` shows where it landed, `fell_silent` whether the seek ended the sound | 2 x 10 seeks |

For `click` and `seek` the recording is compared with the decoded song, because sound alone proves nothing: in rehearsal Crinkle, clicked while
paused, let out 150 ms of the song before first, and a plain "first non-silent sample" called that a 5 ms start. Repeated bars are told apart
because the match must be near perfect. `holes_in_the_sound_ms` counts dropouts between the seek and the end of the recording.

`cpu` counts the pictures in the visualiser's place (`visualiser_pictures_per_s`: with it, then without) and fails when none come, or when some still
do after it was put away. A song that has words shows those instead; the test album's have none. In this column it gets 30 pictures a second.

`changed` is 2,000 changed points of the area and `done` fewer than 200 still missing, the same count for both apps, whose areas differ in size: one small dark
cover is under 400. In `scroll` the list counts as moving when a look differs over more than half the width and half the height of the page; a late cover changes
only its own column. Rows whose text comes late, which only Feishin has, therefore count as moving. In about 30 rehearsals the last covers in
Crinkle came 0 to 130 ms after the stop, and once 2.2 s after it, for a reason not found.

Screen times come from polling the screen every 2 to 4 ms, sound times from the sink's monitor. A small player that asks
PulseAudio for 10 ms is heard after 20 to 25 ms, measured in each `click` run as `measuring_chain_ms`; nothing is taken off either app's numbers. The
monitor hands over 5.3 ms at a time and a sound may be dated that much too early, for both alike, so the table gives no ratio for a click under 10 ms. Album, songs and words are picked by a fixed rule, once per login, and never appear in a result.

## Where it isn't even

Favours Feishin:

- It runs unpacked. The AppImage people download must mount itself first.
- Its clicks and keys enter through the debugging port, past the X server; ours are real events. `--input real` sends Feishin
  real ones too. In rehearsal the scroll numbers were alike.
- Its double click is timed from the second press, and its page switches from clicks aimed by the page's own layout.
- Its sandbox is off, which saves processes, and its question "Discard the current queue?" is switched off, which would
  otherwise come between the click and the sound.
- One wheel notch moves Feishin 120 points and Crinkle 24. The harness measures that and turns the wheel until both move alike, so
  Crinkle gets five times the events. At the same speed its rows, 52 points to Feishin's 66, also go by faster.
- Chromium's own helper libraries are counted as installed, but so are our wgpu library and fonts; GTK, Mesa and the like are counted for neither,
  and stay in memory on a "cold" start.

Favours Crinkle:

- Feishin's home page picks new albums and loads their covers at each start; ours shows what it had. That is the design, but much of
  its start is the network. `first_content` too waits for several answers of the server, one after the other: with 0.3 s added to every answer it came 1 to 3 s
  later, while ours doesn't wait for any. `server_answer` stands beside the starts, and the table says UNEVEN when an app's first contents lie
  more than 20 % apart; then repeat that scenario.
- `cpu` is what the app itself uses. Showing the visualiser's 30 pictures a second costs the X server about 5.5 % of a core on top, more than Crinkle's own
  share; Feishin, which shows no visualiser there, costs it under 1 %. With both added, Crinkle uses more than Feishin while the visualiser moves, and
  less without it. The rows `screen_server_playing` say how much. A real desktop has its own way of showing a window, so its share will differ.
- Feishin searches on the server, we search in memory. Its `search` time holds a debounce and a round trip.
- Feishin's song list is switched from 33 pages to one endless one, which its users must do themselves to scroll it all. It then
  loads rows while scrolling; ours are all in memory.
- Feishin's debugging port is open, which costs a little memory.
- Its page area is a fifth larger than ours, and beside its lists of albums and songs it draws a column of filters.

Neither: the pages differ. At this size Crinkle shows 3 covers on Home, 6 on Albums, 9 on Artists and 12 small ones on Songs, and up to 6 in a search; Feishin
1 on Home, 4 on Albums, 12 on Artists, 8 small ones on Songs and about 9 small ones in a search. Every one of them has to be there for `done`, and one not seen before comes from the server. Feishin fades its covers in, and
`done` waits for the end of that.
Words to search for are picked by the server's answers: their last letter must change artists, which Crinkle shows first, and albums or songs. The pointer rests on its target for 0.12 s before every click. Crinkle fetches the song it was left on when it starts; before `click` and `seek` it is left on a song that isn't measured, then its song cache is emptied. Playing for
the bench tells the server "now playing" and leaves a play queue there, as any use of the apps does; no song plays long enough to count.

A virtual screen has no display to wait for, so frame times say what the app delivers at 62.5 Hz, not what a monitor would show. All network times
depend on the server and the hour; the apps take turns, so a slow minute hits both. `uncached` clicks swing most: in rehearsals of five songs the medians were 290 to 610 ms for
Crinkle and 320 to 1000 for Feishin, and either came out ahead. So give their ratio only with `server_answer` and the quartiles beside it. `frame_ms` is 16.0 at best in the median, so look at late frames and CPU per frame.

## Files

`compare.py` scenarios and report · `apps.py` how each app is driven · `stage.py` screen, sound, bus, control group ·
`x11.py` input, pictures, repaint events · `ear.py` listening and seek matching · `library.py` what to play and type ·
`measure.py` the older, simpler tool, which works on any program.

Crinkle is driven by position, from `app/theme.blood`: when tiles, tabs or song rows move, the numbers at the head of `Crinkle` and in `play_row` in `apps.py` must
follow, and the first line of the sign-in page in `prepare`. An album's page is rolled 192 points first, or its seventh song would lie under the edge.
The seek bar is found by two clicks and what MPRIS then says; volume and pause go through MPRIS, as they aren't timed. After
`prepare`, look at `~/.local/share/chillifries-toolchain/bench/crinkle/crinkle-prepared.png`: it must show Home, signed in, with a song in the player and Up next at the right.
Profiles live beside it. They hold a session and the library's names, so they stay out of the project; so do pictures from `--pictures`.
