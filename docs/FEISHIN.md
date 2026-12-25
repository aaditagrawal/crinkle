# What to borrow from Feishin

Compared against [Feishin 1.17.0](https://github.com/jeffvli/feishin/tree/v1.17.0). The notes below distinguish
the lyric lookup that ships in Crinkle from ideas for later releases.

## How the lyrics get here

Feishin [prefers the music server, with NetEase and LRCLIB enabled](https://github.com/jeffvli/feishin/blob/v1.17.0/src/renderer/store/settings.store.ts#L2045-L2059).
Its [selection logic](https://github.com/jeffvli/feishin/blob/v1.17.0/src/renderer/features/lyrics/api/lyrics-api.ts#L84-L186) gives a listener's explicit choice priority.
The [desktop lookup](https://github.com/jeffvli/feishin/blob/v1.17.0/src/main/features/core/lyrics/index.ts#L77-L179) searches enabled services concurrently using the song title and first artist,
then checks the best match. [The matcher](https://github.com/jeffvli/feishin/blob/v1.17.0/src/main/features/core/lyrics/shared.ts#L28-L94) compares artist and title separately
and favours timed results. [SimpMusic](https://github.com/jeffvli/feishin/blob/v1.17.0/src/main/features/core/lyrics/simpmusic.ts) and [Genius](https://github.com/jeffvli/feishin/blob/v1.17.0/src/main/features/core/lyrics/genius.ts) are available as additional sources.

Crinkle implements that source selection and automatic matching in Blood. It makes a separate choice about
when to send metadata. Feishin [starts an online promise before it finishes checking local lyrics](https://github.com/jeffvli/feishin/blob/v1.17.0/src/renderer/features/lyrics/api/lyrics-api.ts#L278-L332).
Crinkle waits for Navidrome to return no usable words for the playing song. Upcoming songs can be
prefetched from the music server. Only playback or an explicit **Find online** can start an external search.

| Source | What Crinkle requests |
| --- | --- |
| Navidrome | `getLyricsBySongId` with the library ID and enhanced word timing. Timed or plain server text wins. |
| [LRCLIB](https://github.com/jeffvli/feishin/blob/v1.17.0/src/main/features/core/lyrics/lrclib.ts) | Title and lead artist. Use synced LRC or plain text in the result, or fetch a matched record by ID. |
| [NetEase](https://github.com/jeffvli/feishin/blob/v1.17.0/src/main/features/core/lyrics/netease.ts) | Lead artist and title. Fetch the original lyric for a matched song ID. |
| [SimpMusic](https://github.com/jeffvli/feishin/blob/v1.17.0/src/main/features/core/lyrics/simpmusic.ts) | Title. Check the artist locally. Use the supplied text or request the lyric by video ID. Off by default. |
| [Genius](https://github.com/jeffvli/feishin/blob/v1.17.0/src/main/features/core/lyrics/genius.ts) | Lead artist and title. Extract only plain text from lyric containers on a matched Genius page. Off by default. |

Open **Settings → Online lyrics** to change providers. Turning all four off leaves **Server only**.
The app sends no Navidrome credentials, library ID, server address, album or duration to outside services.
A provider can see the request, the device's network address and its own result ID when Crinkle requests a match.
The [HTTP client](../nav/lyric_sites.blood) uses fixed HTTPS origins, no redirects, a five-second limit per
request and a 2 MiB response limit. No online lyric is saved to disk. Changing the selection clears the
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

## What I would add next

These are proposals. None requires a new top-level page.

1. **Album and artist radio.** Feishin has [artist](https://github.com/jeffvli/feishin/blob/v1.17.0/src/renderer/features/context-menu/actions/play-artist-radio-action.tsx) and [album](https://github.com/jeffvli/feishin/blob/v1.17.0/src/renderer/features/context-menu/actions/play-album-radio-action.tsx) queue actions.
   Crinkle's [Navidrome client](../nav/calls.blood) already accepts those IDs. Put Radio beside Play on both
   pages and offer Play now, Play next or Add to queue. Keep the existing queue intact on no results or error.
2. **Per-song lyric corrections.** Let the source name open [a search picker](https://github.com/jeffvli/feishin/blob/v1.17.0/src/renderer/features/lyrics/components/lyrics-search-form.tsx)
   and offer [a timing offset](https://github.com/jeffvli/feishin/blob/v1.17.0/src/renderer/features/lyrics/api/lyrics-api.ts#L84-L115). Save the chosen provider ID and
   adjustment per server, account and recording. Include Reset. Turning off a provider should override that choice.
3. **Playlist folders.** Feishin [derives a tree from a name separator](https://github.com/jeffvli/feishin/blob/v1.17.0/src/renderer/features/sidebar/components/playlist-folder-tree.tsx#L60-L146).
   Start with collapsible groups in the rail. Keep playlist IDs, order and drag targets stable. Grouping locally
   should never rename a shared playlist on the server.
4. **A choice at the end of the queue.** Feishin [offers similar or random selections](https://github.com/jeffvli/feishin/blob/v1.17.0/src/renderer/features/settings/components/playback/auto-dj-settings.tsx#L28-L102).
   Keep Crinkle's [personalised continuation](../core/think.blood) as the default, with Stop and Library shuffle
   as alternatives. An explicit queue edit or sleep timer should always win.
5. **Navidrome smart playlist rules.** Feishin has a [nested rule builder with limits and sorting](https://github.com/jeffvli/feishin/blob/v1.17.0/src/renderer/features/playlists/components/playlist-query-builder.tsx).
   Crinkle already recognises smart lists and protects their contents from direct edits. Start with a read-only
   rule summary and preview. Preserve unknown clauses and ordering before offering a save action.
