# Crinkle: design

A desktop player for one Navidrome server. Linux and macOS. Blood, native GPU window, no web view.
It is its own product: own name, own mark, own layout decisions. References set the mood only.

## The one idea
**A black body, charcoal tiles on it, and the music brings the colour.**
The chrome is gray scale. Covers keep their colours everywhere. The open page is lit from the top by its cover, and the
tile with the words is one flat fill in the colour of the cover that plays (`State.accent`), with text on it that reads at
4.5:1 or better. A gray cover gives a pale tile. Nothing else has a hue.
Colour never works alone: the playing row also shows a moving sign where its number was (a still one while paused).

## Rules
- Tiles with generous corners, a hair of body between them, a rim of light at 1 pt. No shadows, no lines between areas:
  tiles and fills do the separating. At most one line in a tile, under a table's head.
- One tile of a page may stand out: pale with ink text, or in the colour of the music.
- Actions are circles, choices are pills, the chosen pill is paper. One paper circle on a page: play.
- Big things are light: page titles and numbers in the light weight, set tight. Semibold only where a word matters.
  A small quiet label over a large statement. Nothing under 12 pt. No all-caps.
- Almost no copy. An icon or a number beats a word. One word beats two. No subtitles, no onboarding, no empty-state
  sentences, no tooltips that repeat a label, no toasts for things you can see. Errors are one short line where the thing failed.
- One face at a time: Geist, or by choice the rounder Nunito or Geist Mono, for the whole window (`docs/FONTS.md`). It is chosen in
  the tile of the colours, each `Aa` in its own face. Figures are set right where they stand in a column. The stream format is
  monospaced in Geist too.
- The views give sizes for Geist; a family has its own size for each (`Type.size`), and says its widths and letters itself.
  No view may count on a width of Geist.
- Spaces are 4, 8, 12, 16, 20, 28 or 40. Text keeps the tile's margin; covers too.
- Motion is short and only explains: selection slides, the lyric glides, a word fills while it is sung.
  Nothing loops while paused. Idle costs zero frames.
- Dark only.
- `docs/COPY.md` is the closed list of visible strings, accessible names, errors and number formats. A string that isn't there doesn't ship.
- What can be clicked says so by itself: the bars show a playhead and time on hover, a timed lyric line brightens on hover,
  a collapsed playlist shows its name on hover and focus, the player's cover shows an expand icon.

## Tones and measures
`app/theme.blood` holds all of them and is the only place that does; no other file names a colour or a font.
Keyboard = a 2 pt frame in paper, or on a pale block one in ink inside it. A name that is a link is underlined instead.

## Layout (1280 x 800 reference, min 960 x 600)
- **Top** holds the four pages, Settings and Search. Leave the Mac window buttons clear at every zoom level.
- **Rail** lists playlists with cover, name and count. Collapses to covers below 1100 wide. At its foot the Crinkle logo, and at the
  right end the `+` for a new playlist. Collapsed, the `+` is the last cell of the list.
- **Centre**: a hero in the light of its cover, then a table or shelves.
  An album stands there with its sleeve, sharp and in its margin; its artist over the title, then year, songs and length.
  Table: index, cover, title over artist, album, plays, time. The head is sticky. Virtualised. The title is never wider than
  640, so in a wide window the album stands close to its song. An album's own table has no covers, and an artist only under a
  song that isn't by the album's.
- **Right** has *Up next* above the *Lyrics* and *Visualiser* tabs. The selected tab fills the remaining height.
  The lyrics use the colour of the cover. The current line is bright, the others fainter. It glides to keep its place.
  Past four lines (a seek) the words are at the new place at once.
  Five seconds or more with nothing sung, in the song or before its first line: dots that fill in turn.
  Click a timed line to seek or scroll through plain text. Missing lyrics open the visualiser automatically until the listener chooses a tab.
  With nothing playing and nothing queued there is no column, and the page has its room. The first song brings it in one
  frame, and so does anything carried: then it lies over the page, which does not move.
- **Player**, a tile along the foot: cover, title, artist, star, previous, play, next, the **bars**, elapsed and length,
  format as it is received, volume. Below 1100 the repeat mark shows only in now playing; O works everywhere. The numbers' box
  fits the song's length and stays so until the song ends.
  *Bars*: the real waveform of this song as thin vertical ticks: played paper, buffered mute, the rest faint. Click or drag to seek.
  Its loudest part fills the height and half of the bars stand above the middle, whatever the master; louder is never lower.
  While the song still comes in the scale holds, and settles once it is all there.

## Pages
Home (Shuffle all, four rings, Recently played, Recently added), Albums grid, Artists list, Songs table, album, artist,
playlist, search results, now playing (full window: cover in colour, lyrics, bars), sign in (server, name, password, one button).

**Albums** has a line of pills over the covers: the genres of the library, the largest first, and at its right end the order.
A genre filters the grid at once and again lets it go; the last pill unfolds the rest. An order chosen again turns round. What is
chosen holds while the app runs. All of it comes from the library here, nothing is asked. Arrows go straight to the covers, Tab
reaches the pills. Where both don't fit side by side the orders get a line of their own.

**An artist** opens at once with five top songs, those heard most here. The server is asked once for each artist while the app
runs; the songs it names take the first places, and artists like this one that are in the library stand at the end. A late
answer never moves a page that was already scrolled.

**Now playing** is two large tiles. Left the cover, with title and artist under it, in the light of the cover. Right the
words, as large as the window allows, on the colour of the music; where the server knows the time of every word, each fills
as it is sung, and otherwise the line lights as a whole. A song without words has a visualiser there.

**Sign in** has the crew on a pale tile: a tall fry, a crinkle cut one, a fat chilli and a small loudspeaker, flat shapes
with faces of a few strokes (`app/crew.blood`). Their eyes follow the pointer, or the line that has just got the caret, and
each leans to that line on a spring of its own. Typing makes them bob. On the password line they duck in turn. The fry
turns away and whistles, the crinkle cut one squeezes its eyes shut and the speaker sinks behind the edge. The chilli pulls
its cap down. Only after a pause does it lift a corner, and the next key brings the cap back down. The crew sees no text.
They nod to a beat while waiting for the server. If it says no or can't be reached, they shake their heads and droop until
something is typed. When it says yes the library opens at once. They crouch and spring off over it one after another.
At rest one of them blinks every four to nine seconds. With reduced motion they change pose without moving, blinking or
peeking. The four keep their colours in every theme.

**The field** behind Shuffle all is the whole library on an old display: one lamp for a song, in the order they joined, the
oldest at the left, column by column. Unplayed is an unlit lamp, new a pilot light, played a glow, starred a large one, and the
last ones heard burn white. The playing song is the only colour. Resting on a ring lights its songs alone. Shuffle sends one
wave out of its block, under half a second. Songs share a lamp only when they no longer fit 5 pt apart, and in
a wide window few songs have large lamps, up to 29 pt apart. Nothing lies under the
block, and the light sinks under the words. Collections keep the light of their cover: their songs are listed right below it.

**Without the server** nothing is said but the line beside the mark. Songs that are not on this disk step back, in the lists and in Up next: words in
the quietest tone, the cover at a third. What is still bright plays. When the server is back they are all bright again.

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
They live beside the lyrics tab in both views. V or a click steps through the designs. In Now Playing with Lyrics selected, clicking the cover shows a visualiser beside the words.
They must be understood within a second: the kick, the voice and the loudness are seen, not guessed. Black ground, dots in the
colours of the playing cover.
The four corners open the visualiser fullscreen with a 36 pt margin. Hide the player and keep a small exit button.
Escape returns to the same page and L goes straight to lyrics.
They follow what is heard, not what is decoded. On pause the dots settle and then nothing is drawn. One that is opened while paused is a single clear picture. Reduced motion shows a still field.
How a picture gets to the screen is never seen: with or without a surface of its own the board has the same pixels, and nothing blinks between the two.
Few and excellent: ship only those that still look good after ten minutes.

## Doing things to songs
No menus, no right click (the toolkit never hears one on Linux), no dialogs. Things are moved by hand, or by one key.

| What | Pointer | Key, on the row under the cursor |
|---|---|---|
| Play next | the `next` arrow that appears in the plays column while a row is hovered | N |
| To the end of the queue | drag the row onto Up next, below the last row | Shift+N |
| Reorder Up next | drag inside it | Alt+Up, Alt+Down |
| Remove from Up next | the cross that appears while a row there is hovered | Delete |
| Clear Up next | the bin that appears in its head while the pointer is on the tile; the playing song goes on | |
| Keep the queue as a playlist | the `+` beside it; the name is typed in the rail | |
| Take the last queue edit back, or a deleted playlist | | Ctrl/Cmd+Z |
| Add to a playlist | drag the row, or the hero of an album, onto the playlist in the rail | |
| New playlist | drag onto the `+` at the foot of the rail, or click it; its name is typed in place | |
| Remove from the open playlist | the cross on the hovered row | Delete |
| Reorder the open playlist, in its own order | drag inside it | Alt+Up, Alt+Down |
| Rename the open playlist | click its title; Enter keeps, Escape drops | F2 |
| Delete the open playlist | the bin beside its buttons: the first click inverts it, the second within 3 s does it | |
| Repeat this song | the repeat mark after `next` in the player; below 1100 pt, in now playing | O |
| Sort Songs and any song table | click `Song`, `Album`, `Plays`, the star or the clock; again turns it round | |
| Rate a song | the five small stars of its row, there while it is hovered or rated; the one that is set takes the rating away. Left out where the table has no room | Shift+1 to Shift+5, Shift+0 for none; with no row in question, the song that plays |
| Choose several songs | Ctrl/Cmd+click takes one more or lets it go, Shift+click everything between | Shift+Up, Shift+Down; Ctrl/Cmd+A all, Esc none |
| Do it to all that is chosen | drag any of them; the pile shows its number | N, Shift+N, F, Shift+0 to Shift+5, Delete |
| Sleep timer | the moon in the player: 15, 30, 45, 60 minutes, end of the song, off; the minutes left stand in it. Below 1100 pt it takes the place of the radio mark while it runs | Z |
| Open the artist or the album | click the name, in any row, in the player bar, in now playing | A opens the album |
| Settings | gear beside Search or the Crinkle logo below playlists | Ctrl/Cmd+, or T |
| Sign out | at the bottom of Settings, confirm within 3 s | |

A dragged song is its cover, lifted by nothing but an ink edge, beside the pointer so that what is under the hand can be read; what would take it inverts.
Chosen rows are raised blocks, and neighbours are one block. They are let go with their page, a new order, a plain click or a plain arrow.
The sleep timer lives in the player, not in the window. For its last 8 s the music gets quieter, then it pauses, and comes back at its old
volume. At the end of a song the next one waits at its start. Whoever skips or seeks while it fades is awake, and the timer is over.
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
