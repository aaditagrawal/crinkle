# Features inspired by Feishin

Compared against [Feishin 1.17.0](https://github.com/jeffvli/feishin/tree/v1.17.0). The first group shipped in Crinkle 0.2.0. See also [the library and queue changes in 0.5](#library-and-queue-changes-in-05).

## How the lyrics get here

Feishin [prefers the music server, with NetEase and LRCLIB enabled](https://github.com/jeffvli/feishin/blob/v1.17.0/src/renderer/store/settings.store.ts#L2045-L2059).
Its [selection logic](https://github.com/jeffvli/feishin/blob/v1.17.0/src/renderer/features/lyrics/api/lyrics-api.ts#L84-L186) gives a listener's explicit choice priority.
The [desktop lookup](https://github.com/jeffvli/feishin/blob/v1.17.0/src/main/features/core/lyrics/index.ts#L77-L179) searches enabled services concurrently using the song title and first artist,
then checks the best match. [The matcher](https://github.com/jeffvli/feishin/blob/v1.17.0/src/main/features/core/lyrics/shared.ts#L28-L94) compares artist and title separately
and favours timed results. [SimpMusic](https://github.com/jeffvli/feishin/blob/v1.17.0/src/main/features/core/lyrics/simpmusic.ts) and [Genius](https://github.com/jeffvli/feishin/blob/v1.17.0/src/main/features/core/lyrics/genius.ts) are available as additional sources.

Crinkle implements that source selection and automatic matching in Blood. It makes a separate choice about
when to send metadata. Feishin [starts an online promise before it finishes checking local lyrics](https://github.com/jeffvli/feishin/blob/v1.17.0/src/renderer/features/lyrics/api/lyrics-api.ts#L278-L332).
Automatic matching waits for Navidrome to return no usable words for the playing song. Upcoming songs and offline
albums can be prefetched from the music server. Only playback or an explicit **Find online**, **Search** or result
selection can contact an external source. A saved choice takes precedence on playback while its provider is enabled.
If the chosen recording cannot be fetched, Crinkle can still show the server lyrics.

| Source | What Crinkle requests |
| --- | --- |
| Navidrome | `getLyricsBySongId` with the library ID and enhanced word timing. Automatic matching prefers timed or plain server text. |
| [LRCLIB](https://github.com/jeffvli/feishin/blob/v1.17.0/src/main/features/core/lyrics/lrclib.ts) | Title and lead artist. Use synced LRC or plain text in the result, or fetch a matched record by ID. |
| [NetEase](https://github.com/jeffvli/feishin/blob/v1.17.0/src/main/features/core/lyrics/netease.ts) | Lead artist and title. Fetch the original lyric for a matched song ID. |
| [SimpMusic](https://github.com/jeffvli/feishin/blob/v1.17.0/src/main/features/core/lyrics/simpmusic.ts) | Title. Check the artist locally. Use the supplied text or request the lyric by video ID. Off by default. |
| [Genius](https://github.com/jeffvli/feishin/blob/v1.17.0/src/main/features/core/lyrics/genius.ts) | Lead artist and title. Extract only plain text from lyric containers on a matched Genius page. Off by default. |

Open **Settings → Online lyrics** to change providers. Turning all four off leaves **Server only**.
The app sends no Navidrome credentials, library ID, server address, album or duration to outside services.
A provider can see the request, the device's network address and its own result ID when Crinkle requests a match.
The [HTTP client](../nav/lyric_sites.blood) uses fixed HTTPS origins, no redirects, a five-second limit per
request and a 2 MiB response limit. Crinkle stores the chosen provider, its result ID and the timing adjustment
privately per account and song. External lyric text stays in memory. Changing providers clears the
in-memory results. Skipping or signing out cancels pending work.

[Matching](../core/lyric_match.blood) uses folded text and bounded edit distance, checks numbers and short
names closely, rejects incompatible durations when known, and uses the album to break ties. An online
result names its provider in the Lyrics tab. A failed service cannot veto a usable match from another.
[The parser](../nav/lrc.blood) handles plain text, LRC, enhanced LRC, repeated timestamps and offsets.
An exact match is still uncertain when two versions have the same credits and similar lengths.

Run `blood test nav core store app --timeout 180` for offline fixtures including mismatches, provider failure,
cancellation, source changes, old settings files and timing. `blood run nav.lyric_probe.main` is an optional
live network check using a fictional title and artist, with no account. It prints search counts or errors.
A count of results is not evidence that any of them is the right recording.

### Provider availability

In the 0.2.0 release checks, LRCLIB supplied the same 23 timed lines for a test recording on Linux and macOS.
Genius answered a search on both. NetEase responded on Linux and closed the connection on the test Mac.
SimpMusic rejected both clients with HTTP 403. Its [frontend documentation](https://github.com/maxrave-dev/lyrics-frontend)
describes a challenge for automated requests. Availability depends on the provider and the connection.

If a chosen source fails, Crinkle can still display available Navidrome lyrics. Press **Shift+L** and choose
**Reset** to restore automatic matching. To limit automatic requests to your own music server, disable all providers in Settings.

## Playback and library controls

1. **Album, artist and playlist radio.** Feishin has [artist](https://github.com/jeffvli/feishin/blob/v1.17.0/src/renderer/features/context-menu/actions/play-artist-radio-action.tsx) and [album](https://github.com/jeffvli/feishin/blob/v1.17.0/src/renderer/features/context-menu/actions/play-album-radio-action.tsx) queue actions.
   Crinkle also accepts playlists. Open **Radio** on any of these pages or press **Shift+R**. The [preview](../app/radio.blood) leaves the queue intact
   until you choose Play now, Play next or Add to queue. Empty results and errors leave playback alone.
2. **Per-song lyric corrections.** Click the source name or press **Shift+L** to open [a search picker](https://github.com/jeffvli/feishin/blob/v1.17.0/src/renderer/features/lyrics/components/lyrics-search-form.tsx)
   with [a timing offset](https://github.com/jeffvli/feishin/blob/v1.17.0/src/renderer/features/lyrics/api/lyrics-api.ts#L84-L115). Use **Reset** to clear both the choice and
   adjustment. Turning off a provider suspends that choice. Re-enabling it restores the selection.
3. **Playlist folders.** Feishin [derives a tree from a name separator](https://github.com/jeffvli/feishin/blob/v1.17.0/src/renderer/features/sidebar/components/playlist-folder-tree.tsx#L60-L146).
   Crinkle groups names such as `Running/Morning/Short` locally. Collapse groups without renaming anything on
   the server. Playlist actions and drag targets still refer to the original playlist IDs.
4. **A choice at the end of the queue.** Feishin [offers similar or random selections](https://github.com/jeffvli/feishin/blob/v1.17.0/src/renderer/features/settings/components/playback/auto-dj-settings.tsx#L28-L102).
   **Settings → End of queue** defaults to [For you](../core/think.blood). Library shuffle draws from the library.
   Stop removes upcoming automatic picks and keeps songs you queued yourself. Sleep timers take priority.
5. **Navidrome smart playlist rules.** Feishin has a [nested rule builder with limits and sorting](https://github.com/jeffvli/feishin/blob/v1.17.0/src/renderer/features/playlists/components/playlist-query-builder.tsx).
   Crinkle shows a [read-only summary](../app/rules.blood) of [Navidrome rules](https://www.navidrome.org/docs/usage/features/smart-playlists/)
   and previews up to three results in server order. It keeps unfamiliar clauses in the original JSON and leaves
   rule evaluation and editing to Navidrome.

## Library and queue changes in 0.5

- [Starred](../app/favourites.blood) groups albums, artists and songs in separate tabs. Album and artist edits use Navidrome ids and retry after a disconnect.
- The [playlist picker](../app/destinations.blood) lets one selection go to multiple writable playlists, including one created in the picker. Duplicate checks are per destination.
- [Queue](../app/queue_view.blood) searches the whole list. [Bulk edits](../core/queue_edits.blood) retain entry identity through duplicates. Repeat all suspends automatic picks and respects the sleep timer.
- [Song filters](../app/filters.blood) combine local genre, artist, year, play count, rating and last-play metadata. Applying a filter leaves the queue alone until the listener starts a new selection.
