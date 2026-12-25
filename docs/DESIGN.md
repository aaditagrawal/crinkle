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
ink #000000 · ground #0A0A0A · panel #121212 · raised #1C1C1C · line #262626 · mute #7E7E7E (#6E6E6E on paper) · soft #A3A3A3 · text #F2F2F2 · paper #FFFFFF
Selected = paper box with ink text (inverted block). Hover = raised. Playing row = colour cover + text at full white.
Keyboard = a 2 pt frame in paper, or on a paper block one in ink that lies 4 pt inside it. A name that is a link is underlined instead.

## Layout (1280 x 800 reference, min 960 x 600)
- **Top, 56**: mark · Home Albums Artists Songs (selected is an inverted block) · search box right.
- **Rail, 232**: playlists. 40 pt cover, name, count in mono. Collapses to covers below 1100 wide.
  Its foot, 56: the door, and at the right end the `+` for a new playlist. Collapsed, the `+` is the last cell of the list.
- **Centre**: a hero, then a table.
  Hero 232: the cover blurred to a soft grayscale light field behind a very large title, one line of numbers
  (songs, length), a square Play block and a Shuffle block.
  An album stands there with its sleeve, 232 square, sharp and flush to the corner: its artist over the title, which takes
  36, 30 or 24 pt by its length and up to three lines, then year, songs and length.
  Table: index, cover, title over artist, album, plays, time. Header is icons/short words, sticky. Virtualised.
  The title is never wider than 640, so in a wide window the album stands close to its song.
  An album's own table has no covers, and an artist only under a song that isn't by the album's.
- **Right, 344**: *Up next*, five rows, then **Lyrics** filling everything below it, about two thirds of the column.
  Lyrics are large (22/29), current line paper, others mute, glides to keep the current line at one third.
  A line changes its tone while it glides; past four lines (a seek) the words are at the new place at once. The page ends
  the words in a fade of about two lines, and a line its edge would cut in two goes out as it glides there.
  Five seconds or more with nothing sung, in the song or before its first line: a row of 4 pt squares, one for each second,
  that turn paper as they pass. The keyboard on a line is a 2 pt paper bar at the column's left edge.
  Click a line to seek. Unsynced: plain scroll. None: the column gives its room to Up next.
  With nothing playing and nothing queued there is no column, and the page has its room. The first song brings it in one
  frame, and so does anything carried: then it lies over the page, which does not move.
- **Player, 88 full width**: colour cover 88 flush to the corner · title, artist · star · previous, play, next ·
  the **bars** · elapsed and length in mono · format as it is received (`FLAC 24/96`) · volume.
  Marks are 40 wide and the title has 200, so the bars have the most: 360 at 1280. Below 1100 the repeat mark shows only in
  now playing and the bars take its room (176 at 960); O works everywhere. The numbers' box fits the song's length and stays
  so until the song ends; the volume has the rest.
  *Bars*: the real waveform of this song as thin vertical ticks: played paper, buffered mute, rest line. Click or drag to seek.
  Its loudest part fills the height and half of the bars stand above the middle, whatever the master; louder is never lower.
  While the song still comes in the scale holds, and settles once it is all there.

## Pages
Home (Shuffle all, four rings, Recently played, Recently added), Albums grid, Artists list, Songs table, album, artist,
playlist, search results, now playing (full window: cover in colour, lyrics, bars), sign in (server, name, password, one button).

**Now playing** stands on one left edge, 24 from the cover: the letters of the title begin where the artist and the words do.
The title is 48 on one line. One that would have to shrink by more than a quarter takes two lines of 36, or three of 28. Artist
20, words 28/37. Where the words have 900 or more: title 72 (54, 40), artist 24, words 40/52.

**The field** behind Shuffle all is the whole library on an old display: one lamp for a song, in the order they joined, the
oldest at the left, column by column. Unplayed is an unlit lamp, new a pilot light, played a glow, starred a large one, and the
last ones heard burn white. The playing song is the only colour. Resting on a ring lights its songs alone. Shuffle sends one
wave out of its block, under half a second. Songs share a lamp only when they no longer fit 5 pt apart, and in
a wide window few songs have large lamps, up to 29 pt apart. Nothing lies under the
block, and the light sinks under the words. Collections keep the light of their cover: their songs are listed right below it.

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
They follow what is heard, not what is decoded. On pause the dots settle and then nothing is drawn. One that is opened while paused is a single clear picture. Reduced motion shows a still field.
Few and excellent: ship only those that still look good after ten minutes.

## Doing things to songs
No menus, no right click (the toolkit never hears one on Linux), no dialogs. Things are moved by hand, or by one key.

| What | Pointer | Key, on the row under the cursor |
|---|---|---|
| Play next | the `next` arrow that appears in the plays column while a row is hovered | N |
| To the end of the queue | drag the row onto Up next, below the last row | Shift+N |
| Reorder Up next | drag inside it | Alt+Up, Alt+Down |
| Remove from Up next | the cross that appears while a row there is hovered | Delete |
| Take the last queue edit back | | Ctrl/Cmd+Z |
| Add to a playlist | drag the row, or the hero of an album, onto the playlist in the rail | |
| New playlist | drag onto the `+` at the foot of the rail, or click it; its name is typed in place | |
| Remove from the open playlist | the cross on the hovered row | Delete |
| Repeat this song | the repeat mark after `next` in the player; below 1100 pt, in now playing | O |
| Sort Songs and any song table | click `Song`, `Album`, `Plays` or the clock; again turns it round | |
| Open the artist or the album | click the name, in any row, in the player bar, in now playing | A opens the album |
| Sign out | the door at the foot of the rail: the first click inverts it, the second within 3 s does it | |

A dragged song is its cover, lifted by nothing but an ink edge, beside the pointer so that what is under the hand can be read; what would take it inverts.
Only playlists the user owns take songs. An edit shows at once and is taken back if the server refuses.

## Decided
- A play counts after half the song or 4 minutes actually heard.
- A lost output device pauses; a changed default device is followed.
- Nothing starts by itself after a restart or after sleep. While music plays the machine does not go to sleep by idling.
- Closing the window quits on Linux and hides on macOS; Ctrl/Cmd+Q always quits.
- Letter keys go by the letter, and on a non-Latin layout by the key's place, so every shortcut works everywhere.
- Text in any script is drawn, never a box: faces are chosen per run through `desk`.
- On X11 the first scale comes from the desktop (`Xft.dpi`, then the monitor), so nothing is tiny on a dense screen.

- We hand the system each song at its own sample rate and never change the system's own audio settings. If the system
  mixes at another rate, it resamples, and that is the listener's choice to make in the system.

## Performance contract
Baseline: Feishin 1.17.0 AppImage, same laptop, same server and account, same window size, machine otherwise idle, medians of at least 5 runs.
**Everything our code decides must be at least 10x better**: cold start to first frame, start to usable library, resident memory,
idle CPU, CPU while playing, installed size, search latency per key, frame build time while scrolling, page switch time.
What the network or the sound card decides can't be 10x, so it is measured apart and has absolute targets:
click to sound < 250 ms uncached, < 50 ms cached or prefetched; zero gaps between songs; zero underruns in an hour.
Every number is published in docs/PERFORMANCE.md with the command that produced it, including any that miss.
