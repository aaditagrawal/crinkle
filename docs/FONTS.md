# Fonts

Three typefaces, one of them worn (`app/type.blood`), and the pictures of Noto Emoji. All are under the SIL Open Font License 1.1,
whose texts lie beside the files and go into every package with them.

| Family | Chosen as | Light, regular, medium, semibold | Figures by themselves |
| --- | --- | --- | --- |
| Geist | `geist`, the default | the four weights of these names | Geist Mono Regular |
| Nunito | `round` | Light, Regular, SemiBold, Bold: its stems are thinner, and these have those of Geist's four | Nunito Regular |
| Geist Mono | `mono` | the four weights of these names | Geist Mono Regular |

## Why Nunito
Drawn in the app beside Rubik and Figtree. It is the roundest of the three, its figures are all of one width without a
feature to ask for, and it has Cyrillic and Vietnamese whole. Rubik's figures differ in width and its files are half as
large again; Figtree has no Cyrillic. Its small letters are low, so the app sets it a twentieth larger.

## Where they come from
- **Geist, Geist Mono**: https://github.com/vercel/geist-font, release 1.10.0, `geist-font-v1.10.0.zip`,
  SHA-256 `d1d0044f445342e257e83689207d38c0ebb027906b37f353d31ffb773af13232`. The files are its `ttf` ones, unchanged. Their own
  version number is 1.900.
- **Nunito**: https://github.com/googlefonts/nunito, which has no releases, at commit
  `8c6a9bb9732545b9ed53f29ec5e1ab0ff53c4e6f`: `fonts/variable/Nunito[wght].ttf`, version 3.602,
  SHA-256 `bb55a5ca5c2042335b3991af27c4d0705d0ef41cac6164ac737fd8f2a1e85207`. The four weights are cut out of it by

      uv run --script scripts/fonts.py cut 'Nunito[wght].ttf'

  which pins fontTools 4.60.1, refuses any other source and gives the same bytes each time. Its license reserves no font name.

## Files

| File | From | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| `Geist-Light.ttf` | Geist 1.10.0 | 125,444 | `10a848bde641fde03476e0edac9daeceda693cf76557d0267686f0e3f59d8385` |
| `Geist-Medium.ttf` | Geist 1.10.0 | 127,660 | `a611cc6c46d5d4276a0a48eaa74515770ef05370ed532110a3e555e1840fdc05` |
| `Geist-Regular.ttf` | Geist 1.10.0 | 126,048 | `bcfc822b25d278866568521de92385dc99b40bd2c3e99db954683d54bf600e70` |
| `Geist-SemiBold.ttf` | Geist 1.10.0 | 127,872 | `a79334bea16e53922ead1025dc56417df7a01870f07727189f85c57a7ecd8fd1` |
| `GeistMono-Light.ttf` | Geist 1.10.0 | 147,756 | `c637930d22ba1b7490ce1ab5db4fc70c63f3e06917afd274f3de20b78364a162` |
| `GeistMono-Medium.ttf` | Geist 1.10.0 | 149,328 | `dabddae108229b0e8e7602d27039bd86dd44ac051f920d76d71143399562e3b0` |
| `GeistMono-Regular.ttf` | Geist 1.10.0 | 148,516 | `73abdbd4a4ec5fbe687fe01a6dd4e6113d8586cf70fa8b1649c954241db5a880` |
| `GeistMono-SemiBold.ttf` | Geist 1.10.0 | 149,700 | `f061eca506048a12d272697e1f0d8e30a249d0b79a5f444ac542c8a69d4ca885` |
| `NotoEmoji-OFL.txt` | Noto Emoji, as before | 4,423 | `ab2dcc4de7edccb08a7e453bb88dd21bd3035fd5e8c9a2e977368b0ba3992281` |
| `NotoEmoji-Regular.ttf` | Noto Emoji, as before | 886,572 | `24aaa2a20c9c06ffe9bf04284bfd1f14376a329d10122f902abe2770817eb504` |
| `Nunito-Bold.ttf` | Nunito, cut | 132,268 | `9a580061c1993a96965a02550ba408092145b700ae8af4fa192e5c9ce6f28b76` |
| `Nunito-Light.ttf` | Nunito, cut | 132,348 | `0d530ecea8c111db06b6b70ec0fb7c37226566347203104d0e0932742e1f91e7` |
| `Nunito-OFL.txt` | Nunito | 4,385 | `580df76c95a1ec5ab878ceb25bb3d85c6a076804e9c970c8c6972aea775fdf65` |
| `Nunito-Regular.ttf` | Nunito, cut | 132,328 | `f77f63d124acdb5621049775de8a56fe8cca1dda264bb53926b4c3e95caf8bad` |
| `Nunito-SemiBold.ttf` | Nunito, cut | 132,300 | `f293e52e91671d468fcd7360f25bb7ff2065b1ef5b0ace12133c11a1ce210082` |
| `OFL.txt` | Geist 1.10.0 | 4,384 | `021caa749f89fecd7c2e40a50499de29e84d2bc19251659b47d499c2fbfffc17` |

## After a change
`scripts/fonts.py table` measures the files again for `app/type_table.blood`: which letters each family has, how wide the ones on the pills are and how
much air stands before a title. `scripts/fonts.py check` says whether files, sums and table belong together, and
`app/type_tests.blood` reads the files again by itself. `shots FOLDER "" WIDTH black+cover+cover+mono` draws every page in a
family and lists the texts that have too little room; what is on that list for Geist too are long names.
