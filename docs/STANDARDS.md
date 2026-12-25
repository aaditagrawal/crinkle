# Standards

What Crinkle keeps to, how that was checked, and what is left out on purpose. "Tests" are the ones in the package named; "by hand" was done in a
window nobody saw, on a message bus and a sound server of its own.

## Linux desktop

| Standard | What Crinkle does | How checked | Left out, and why |
| --- | --- | --- | --- |
| MPRIS 2.2, root and `Player` | Every property and method. `PropertiesChanged` names only what changed, `Seeked` only a jump. Volume, shuffle, repeat of one song, and every `Can…` as it is at that moment. Next and Previous leave a paused song paused; the buttons in the window play | Tests in `desk`; by hand with playerctl, busctl, gdbus and the panel of GNOME Shell 51 | `TrackList` (`HasTrackList` is false): GNOME's panel, playerctl and media keys never ask for it, and a queue of thousands would go over the bus at every change. `LoopStatus` `Playlist` turns repeat off: there is no such repeat. `OpenUri`: no schemes, no types |
| Its metadata, `mpris:` and `xesam:` | Track id, length, cover, title, artist, album, album artist, numbers, genre, composer, year, tempo, rating, plays, last played, words. The cover is a local file; the four newest stay | The same | `xesam:url`: it would tell every program the server's address |
| D-Bus | Spoken in Blood without a library. A lost bus is dialled again | Tests with a bus that lies, cuts and hangs | |
| Desktop entry 1.5 | Categories, keywords, `StartupWMClass`, `StartupNotify`, three actions | `desktop-file-validate` | `MimeType`: Crinkle opens no files. `DBusActivatable`: a second launch does the same without a service file |
| Startup notification, xdg-activation v1 | A second launch hands its token to the window that is open, and that window comes forward. Where the token is not taken, the window is opened anew after 0.7 s, which every desktop puts in front | By hand on GNOME Shell 51 (Wayland) and Openbox (X11) | After an icon's Next or Previous GNOME shows a busy pointer for some seconds: the token can only be given back by raising the window |
| Base directories 0.8 | Settings, state, cache and runtime files each in their place | Tests in `store` and `desk` | |
| Icon theme | Nine sizes, scalable, symbolic | By hand in GNOME Shell | |
| AppStream 1.0 | Description, screenshot, releases, content rating, launchable | `appstreamcli validate --pedantic`, `appstream-util validate-relax` | `validate-strict` wants a contact address and translations: there are none |
| Settings portal | Less motion and more contrast, at the start and live. A light desktop makes the first start a light one; after that the listener's choice counts | Tests in `desk` and `app`; by hand with a portal made up for it | The accent colour: covers colour this window |
| Inhibit portal, logind | The machine does not idle to sleep while music plays; the screen may. Before sleep the music pauses, and stays so | Tests in `desk`; by hand with a logind made up for it | |
| PipeWire, PulseAudio properties | The stream has a name, an icon, an id and the role Music | By hand: `pw-dump`, through PipeWire's ALSA plugin and through PulseAudio's | The song's title on the stream: ALSA, which Crinkle plays through, can not change it. The panel has it |
| Outputs that go away | WirePlumber pauses Crinkle over MPRIS when the output it plays on is removed: Bluetooth, USB | By hand with an output that was removed | A plug pulled from a jack is no output removed: PipeWire only changes the port |
| AT-SPI 2 | Nothing reaches a screen reader on Linux: the toolkit has no bridge there. Names, roles, states and values are all in the window's tree, as on the Mac | Tests in `app` | It belongs in the toolkit. Missing, not unwanted |
| Command line, man page | `--help`, `--version`, `--play-pause`, `--next`, `--previous`; `crinkle(1)` | Tests in `app`; by hand | |

## macOS

| Standard | What Crinkle does | How checked | Left out, and why |
| --- | --- | --- | --- |
| `MPNowPlayingInfoCenter` | Title, artist, album, cover, length, place in the song, rate, state, media type, place in the queue | Test in `desk`, on a Mac, which reads it back | |
| `MPRemoteCommandCenter` | Play, pause, stop, next and previous (a paused song stays paused), seek, shuffle, repeat of one song, star. What can not work is switched off | The same test presses each | Rating: the star is there, and a panel shows one of the two |
| Menus | Cmd+Q, Cmd+H, Cmd+M, Cmd+W; the Dock's menu plays, pauses and skips | Test in `desk` for the Dock's menu and About; the shortcuts are the toolkit's, read in its source | |
| Info.plist | Music, macOS 15, high resolution, a word about the local network | `plutil -lint`, `codesign --verify --strict` | `NSAppTransportSecurity`: it governs Apple's own loaders, and Crinkle has its own. Servers without https work |
| Accessibility display options | Less motion, more contrast, live. A light Mac makes the first start a light one | Test in `desk` for motion and contrast; the light start only by reading | |
| `NSAccessibility` | Every control has a name and a role; rows say that they play, are picked or can not play; sliders say their value | Tests in `app` over the tree the toolkit hands over | Sliders are buttons with a value: the toolkit has no such role. VoiceOver itself was not tried |
| Outputs that go away | Headphones pulled out or a headset switched off pause the music | Test in `sound` for the way it is noticed | |

## Sound

| Standard | What Crinkle does | How checked | Left out, and why |
| --- | --- | --- | --- |
| FLAC (RFC 9639), WAV | Decoded here, played at the file's own rate, without gaps | Tests in `sound` | |
| ReplayGain 2.0 | The album's gain among songs of the album, else the song's own; where one is missing, the other. Never past full scale by the peak, and never louder without one | Tests in `sound` and `core` | A switch for it |
| Opus R128 gain, header gain | The server's: it hands out `R128` tags as ReplayGain, 5 dB added, and converts Opus to FLAC with the header's gain applied | Navidrome's source; `ffmpeg`, which the server runs: 6 dB in the header are 6 dB in the sound | |
| Gapless MP3 (LAME), AAC (edit lists), Vorbis, Opus | The server converts them to FLAC and cuts what the encoder added | `ffmpeg`: MP3, AAC and Vorbis come out as long as they went in, Opus one sample longer | Decoders of our own for them |

## Server
