# Chillifries: design

A desktop player for one Navidrome server. Linux and macOS. Blood, native GPU window, no web view.
It is its own product: own name, own mark, own layout decisions. References set the mood only.

## The one idea
**The interface is grayscale. Colour means "playing".**
Every cover is drawn in luminance. The song that is playing, and only it, keeps its colours: in its row, in the
player bar, in the rail when its playlist is the source. Nothing else in the window has hue. No accent colour.
Colour never works alone: the playing row also shows a speaker icon (pause icon while paused) where its number was.

## Rules
- Boxy. Corner radius is 0 everywhere. Hairlines and tone steps separate things, never shadows or cards.
- Almost no copy. An icon or a number beats a word. One word beats two. No subtitles, no onboarding, no empty-state
  sentences, no tooltips that repeat a label, no toasts for things you can see. Errors are one short line where the thing failed.
- One face: Geist (OFL), with Geist Mono for times and formats. Tabular figures. Big light numerals and big tight titles,
  small quiet labels. No all-caps eyebrows.
- 4 pt grid. Row 48. Bar 88. Top 56. Hairline 1.
- Motion is short and only explains: selection slides, the lyric line glides, colour floods into a cover when it starts.
  Nothing loops while paused. Idle costs zero frames.
- Dark only.
- `docs/COPY.md` is the closed list of visible strings, accessible names, errors and number formats. A string that isn't there doesn't ship.
- What can be clicked says so by itself: the bars show a playhead and time on hover, a timed lyric line brightens on hover,
  a collapsed playlist shows its name on hover and focus, the player's cover shows an expand icon.

## Tones (sRGB)
ink #000000 · ground #0A0A0A · panel #121212 · raised #1C1C1C · line #262626 · mute #6E6E6E · soft #A3A3A3 · text #F2F2F2 · paper #FFFFFF
Selected = paper box with ink text (inverted block). Hover = raised. Playing row = colour cover + text at full white.

## Layout (1280 x 800 reference, min 960 x 600)
- **Top, 56**: mark · Home Albums Artists Songs (selected is an inverted block) · search box right.
- **Rail, 232**: playlists. 40 pt cover, name, count in mono. Collapses to covers below 1100 wide.
- **Centre**: a hero, then a table.
  Hero 232: the cover blurred to a soft grayscale light field behind a very large title, one line of numbers
  (songs, length), a square Play block and a Shuffle block.
  Table: index, cover, title over artist, album, plays, time. Header is icons/short words, sticky. Virtualised.
- **Right, 344**: *Up next*, five rows, then **Lyrics** filling everything below it, about two thirds of the column.
  Lyrics are large (22/30), current line paper, others mute, glides to keep the current line at one third.
  Click a line to seek. Unsynced: plain scroll. None: the column gives its room to Up next.
- **Player, 88 full width**: colour cover 88 flush to the corner · title, artist · star · previous, play, next ·
  the **bars** · elapsed and length in mono · format as it is received (`FLAC 24/96`) · volume.
  *Bars*: the real waveform of this song as thin vertical ticks: played paper, buffered mute, rest line. Click or drag to seek.

## Pages
Home (Shuffle all, four rings, Recently played, Recently added), Albums grid, Artists list, Songs table, album, artist,
playlist, search results, now playing (full window: cover in colour, lyrics, bars), sign in (server, name, password, one button).

## Opinionated playback
- Always the original file. Lossless, at its own sample rate, no resampling when the device allows it. No quality menu.
- Always gapless. No crossfade, no equaliser, no speed.
- ReplayGain is applied when tagged and never shown.
- Music never just stops: when the queue runs out, it goes on with songs that belong (radio).
- One shuffle, and it is good: no artist twice in a row, albums spread, recently heard songs held back, skipped songs sink.
- Rings split the library: **Starred**, **Played** (most played first in line), **New** (added in 45 days, unheard), **Unplayed**.
- Everything is keyboard reachable. Space, arrows, / search, L lyrics, S shuffle, R radio from this, F star, Ctrl/Cmd+Q quits anywhere.

## Visualisers
Grids of dots that feel like old hardware remembered well: fluorescent hi-fi displays, flip dots, punched paper, halftone print,
phosphor that lingers. Original designs, drawn by our own maths. No copies of known visualisers, skins or characters.
They live in now playing (key V, or a click on the cover, steps through them) and as a small one in place of the lyrics when a song has none.
Grayscale like everything else; the dots may take the colours of the playing cover, because colour means playing.
They follow what is heard, not what is decoded. On pause the dots settle and then nothing is drawn. Reduced motion shows a still field.
Few and excellent: ship only those that still look good after ten minutes.

## Performance contract
Baseline: Feishin 1.17.0 AppImage, same laptop, same server and account, same window size, machine otherwise idle, medians of at least 5 runs.
**Everything our code decides must be at least 10x better**: cold start to first frame, start to usable library, resident memory,
idle CPU, CPU while playing, installed size, search latency per key, frame build time while scrolling, page switch time.
What the network or the sound card decides can't be 10x, so it is measured apart and has absolute targets:
click to sound < 250 ms uncached, < 50 ms cached or prefetched; zero gaps between songs; zero underruns in an hour.
Every number is published in docs/PERFORMANCE.md with the command that produced it, including any that miss.
