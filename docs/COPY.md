# Crinkle copy

Only text in backticks in the surface and error tables appears verbatim. The format table governs numbers.
Names, titles, search input, credentials and lyrics come from the user, the server or a selected lyric provider. Preserve their spelling and case.
Mask the password. Omit missing metadata and its separators. Clip long names at the edge. Reveal the full name on focus.
No other headings, hints, captions, tooltips, banners, confirmations or status messages.

## Visible strings

| Surface | Allowed content |
| --- | --- |
| Top bar | `Home`, `Albums`, `Artists`, `Songs`, then a gear with `Settings` where room permits. Search field shows a magnifier and `Search` until typed into. |
| Rail | Playlist cover, name and song count. Crinkle mark for Settings and plus for new playlist at the foot. Below 1100 pt, cover only until hover or focus reveals the name. |
| Top of a page | An album's artist over its title, any other collection its name alone. Under it one line: year when applicable, song count, total duration, with a middle dot between, as in `2016 · 10 songs · 35 min`. An empty collection has no duration. Icon only for play and shuffle. |
| Table header | On Songs place `Filters` above the index and cover. `Song`, `Album`, `Plays`, then a star icon for the rating and a clock icon for duration. |
| Song row | Index, cover, title over artist, album, play count, rating as five small stars while hovered or rated, duration. On an album omit cover and album, and the artist where it is the album's. Replace the index with a speaker while playing or pause bars while paused. |
| Next | `Up next`, then covers and titles over artists in play order. Hide the whole section when empty. |
| Lyrics | `Lyrics` and `Visualiser` tabs with a disclosure arrow. A pause of 5 s or more is a row of dots. Keep both tabs available while looking up lyrics and when no lyrics are available. |
| Lyrics status | Name the online source beside the tabs. `Looking for lyrics…`, `No lyrics on Navidrome`, `No matching lyrics` or `Couldn’t load lyrics`. Offer `Find online`, `Lyrics settings` or `Try again` as appropriate. |
| Settings | `Theme`, `Accent`, `Glow`, `Font`, `Interface size`, `Online lyrics`. Independent `LRCLIB`, `NetEase`, `SimpMusic` and `Genius` buttons. `Shares title and artist when Navidrome has no lyrics.` or `Server only`. |
| Spatial stereo in Settings | `Spatial stereo` with `Off` (default), `Auto`, `Speakers` and `Headphones`. |
| Player bar | Cover, title over artist, elapsed time, duration, stream format. Icon only for star, previous, play or pause, next, repeat, radio, sleep timer and mute. Below 1100 pt leave out repeat; its key still works. Waveform and volume slider have no text. |
| Home | `Shuffle all` over the count of all songs, with crossed arrows in a round button. The four sets, then `Recently played` and `Recently added` over album covers with titles and artists. Omit empty shelves. |
| The four sets | `Starred`, `Played`, `New`, `Unplayed`, each over its number. The number stands alone, without `songs`. Nothing above them. |
| Open set | Its label as the title of the page, then the song table. |
| Albums | Genres as pills, written as the library has them, the largest first. When they need more than one line, `+{count}` behind the last one that fits, and `–` behind all of them. The orders `Name`, `Artist`, `Year`, `Added`, `Plays` in one pill, with a triangle beside the chosen one. Then cover, album title and artist. |
| Artists | Cover and artist name. Nothing above the grid. |
| Songs | Song table only. |
| Album | Top of the page and song table. Use track numbers for the index. |
| Artist | Top of the page, then `Top songs`, `Albums`, `Songs` and `Similar artists` over their respective groups. Omit empty groups. |
| Playlist | Top of the page and song table. Use playlist order for the index. |
| Search | Query stays in the field. `Artists`, `Albums`, `Songs`, `Playlists` only above groups with matches. Use rail entries for playlists. Show `No results` only for a completed search with no matches. |
| Now playing | Cover, title, artist, lyrics and the player bar controls and values, repeat at every width. Show each once. A long title takes up to three lines. Icon only for return. |
| Sign in | The greeting `Hello.` over persistent field labels `Server address`, `Username`, `Password`. One button, `Sign in`. The crew beside it says nothing, and screen readers pass over it. |
| Offline or connection trouble | One connection error from the list below, before the tabs, below 1100 pt at the far end of the tabs, or under the server field at sign in. |
| Song that can't play | Slashed speaker icon only in the index slot or over the cover in Up next. One playback error in place of the artist. |
| Window title | `Crinkle` in every state. |

### Browsing and queue controls

| Surface | Allowed content |
| --- | --- |
| Starred | `Songs`, `Albums`, `Artists` and the current count |
| Playlist picker | `Add to playlist`, `Find or name a playlist`, `Create`, `Cancel new`, `New`, `Skip duplicates`, `Add`, `Add to {count}`, `No results`, playlist names, song and page counts |
| Full queue | `Queue`, `Search queue`, `Clear search`, `Repeat all`, `Select all`, `Deselect`, `{count} selected`, `Jump to playing song`, `Shuffle Up next`, `Up`, `Down`, `Play next`, `Last`, `Remove`, `Add to playlist`, `Queue is empty`, `No results` |
| Filters | `Filter songs`, `Genre`, `Artist`, `Year`, `From year`, `To year`, `Plays`, `Minimum plays`, `Maximum plays`, `Rating`, `Any`, `1+`, `2+`, `3+`, `4+`, `5`, `Last played`, `Never`, `Last 7 days`, `Last 30 days`, `Over 30 days ago`, `Reset`, `Apply`, `Check the year and play ranges`, `Clear filters` and a summary of active fields |
| Keyboard shortcuts | `Queue`, `Repeat all`, `Add to playlist`, `Star song`, `Star album or artist`, `Filter songs` and their keys |

## Accessible names

These strings are spoken only. Braces indicate runtime values. Use the visible label for a named control.
Expose selection, disabled state, keyboard shortcuts and slider values through accessibility properties.

| Control or indicator | Accessible name |
| --- | --- |
| Search field | `Search queue` in Queue and `Search` elsewhere, even when filled. The magnifier is decorative. |
| Collection star | `Star album`, `Unstar album`, `Star artist`, `Unstar artist` |
| Queue and picker controls | `Open queue`, `Previous page`, `Next page`, `Add to playlist` |
| Playlist cover in collapsed rail | `Open playlist {name}` |
| Triangle at the top of a page | `Play {name}` |
| Crossed arrows there | `Shuffle {name}` |
| Title of the listener's own playlist | `Rename {name}`. Its field is named `Playlist name`; nothing is visible but the name. |
| Bin there | `Delete {name}`. The visible sign is the bin alone, inverted while it waits for the second click. |
| Plus and bin beside `Up next` | `New playlist from Up next`, `Clear Up next` |
| Clock header | `Duration` |
| Star header | `Rating` |
| Small stars in a row | `Rate {title} {1 to 5}`; the one that is set, `Remove rating` |
| Moon in the player | `Sleep timer`, described as `off`, `{minutes} min` or `end of song`. Visible are the moon or the minutes left as a number alone. |
| Chosen rows | Their own names, exposed as selected. The number on a dragged pile is decorative. |
| Count | Spoken as it is written: `1 song` or `{count} songs` |
| Row speaker, pause bars, slashed speaker | `Playing`, `Paused`, `Unavailable` respectively. These are indicators. |
| Song row, including Up next | `Play {title} by {artist}` |
| Player cover | `Open now playing` |
| Outline or filled star | `Star song` or `Unstar song` |
| Previous, triangle, pause bars, next | `Previous song`, `Play`, `Pause`, `Next song` |
| Radio tower | `Start radio from this song` |
| Waveform slider | `Seek` with elapsed time and duration |
| Next arrow on a hovered row | `Play {title} next` |
| Cross on a hovered row | `Remove {title}` |
| Repeat mark | `Repeat this song` or `Stop repeating` |
| Plus at the foot of the rail, or at its end below 1100 pt | `New playlist`. Its field is named `Playlist name`; nothing is visible but what is typed. |
| Account control in Settings | `Sign out`, then `Confirm sign out` for three seconds. Closing Settings cancels confirmation. |
| Sorted header | The visible label with `ascending` or `descending`. A 5 pt triangle shows the way. |
| Gear beside Search and logo below playlists | `Settings`. The panel names each control and shows its value. The cross and the surrounding shade both say `Close settings`. |
| Swatches of the body | `Black`, `Graphite`, `Paper`, with selection |
| Swatches of the accent | `Colour of the cover`, `No colour`, `Ember`, `Sun`, `Leaf`, `Sea`, `Iris`, with selection |
| Swatches of the light | `Light of the cover`, `Light of the colour`, `No light`, with selection |
| Swatches of the typeface | `Geist`, `Rounded`, `Monospaced`, with selection. On each stands `Aa` in its own face |
| Visualiser | `Next visualiser`. The four corners say `Fullscreen visualiser` or `Exit fullscreen`. |
| Speaker or muted speaker | `Mute` or `Unmute` |
| Volume slider | `Volume` with percentage |
| Lyrics heading and arrow | Two selectable buttons and an independent `Collapse panel` or `Expand panel`. |
| Synced lyric line | `Seek to {time}` with the line as its description. Plain lyrics are text. |
| Down chevron in now playing | `Close now playing` |

Ignore the mark, duplicate covers, decorative arrows and arcs in the accessibility tree.
Use the name of a set for its button. Announce each new error once at its source.

## Errors

This list is closed. Show one line at the failure. Clear it on recovery. Never display a server response or path.

| Exact line | When and where |
| --- | --- |
| `Invalid server address` | The address cannot be parsed. Under the field. |
| `Sign in failed` | The server rejected the credentials. Above the button. |
| `Offline` | The device has no network and the server is unreachable. |
| `Server unreachable` | Connection attempts timed out or failed after retries. |
| `Secure connection failed` | Certificate verification failed or the server tried to switch to insecure transport. |
| `Library unavailable` | Library fetch failed after retries with no usable snapshot. In the library area. |
| `Song unavailable` | The file is missing or access was denied. On the failed row. |
| `Can't play song` | Streaming or decoding failed for this song after retries. On the failed row. |
| `No audio output` | The device cannot play audio. In the player bar in place of the format. |
| `Can't save changes` | A local write failed and a user change would be lost. Beside the affected control. |
| Genre over the albums, order beside it | The visible label, selected when chosen; the chosen order with `ascending` or `descending`. |
| `+{count}` and `–` behind the genres | `More genres`, `Fewer genres` |

Show nothing for an empty collection, missing art, a cleared query, loading the library, buffering or a successful action.
Disabled controls, cover slots, the waveform and the changed selection already show these states.
Keep retries, token renewal, pending play counts, cache misses and background sync silent. If renewal fails because
credentials expired, show sign in. For a shared outage show the connection line once and leave song rows unmarked.
Skip an individually failed song. Keep the error on its row even when offscreen. If a direct play request fails
with no row in view, show the line in the player's artist slot until the next song starts. Never interrupt playback.

## Numbers and dates

Figures end on one line at the right of their column. In Geist the stream format alone is set in Geist Mono.
Keep a space between a number and its unit, and a middle dot with a space on either side between facts on one line.

| Value | Format | Example |
| --- | --- | --- |
| Song count | Grouped integer and `song` or `songs`, no icon. In the four sets the integer alone. | `67 songs`, `1 song`, `3,400 songs` |
| Length of a collection | Whole minutes, rounded, at least 1. From one hour hours and minutes, and no minutes when there are none. No seconds. | `35 min`, `2 h 31 min`, `4 h` |
| Length of a song or elapsed time below one hour | Minutes and two-digit seconds. Drop fractional seconds. | `3:07` |
| Length of a song or elapsed time from one hour | Hours, two-digit minutes and two-digit seconds. Hours can exceed 23. | `27:04:09` |
| Plays | Grouped integer, including zero. | `1,024` |
| Bit depth and sample rate | Stream codec, bits, slash, kHz. Keep significant decimals. Omit the pair if either value is unknown. | `FLAC 24/44.1` |
| Year | Four digits. | `2025` |
| Date | Day, short English month, four-digit year. Use only where a full date is supplied and called for. | `7 Mar 2025` |

## Remove the need for instructions

- Give each song one of the four sets. Take starred songs first, then songs with plays, then unheard songs added within
  45 days, then all remaining unheard songs. Put frequent plays first in Played. A filled star always means a user star.
- Draw each set's share of the library as an arc beside its number. Open the matching list on activation. Keep zero counts visible and disabled,
  but leave every count out, and its place empty, until the library is known.
- Keep Shuffle all above the four sets. Inside a collection the round buttons at its top act on that collection. Use the same crossed arrows.
- Use a speaker to identify the playing row. Swap it for pause bars on pause.
- Open now playing from the player cover. Give it a focus outline and a pointer cursor. A down chevron returns to the prior view.
- Give the waveform a playhead and a drag cursor. Show the target time in the elapsed slot while dragging.
- Highlight a timed line on hover or focus. Give plain lyrics a text cursor. L opens the words from the visualiser.
  Keep both tabs when folded and let a click on either unfold the panel.
- Put the radio action beside transport so R has a visible equivalent. Show automatic continuation as ordinary upcoming songs.
- Show the format of the stream received. A server conversion to FLAC says nothing about the original file's quality.
