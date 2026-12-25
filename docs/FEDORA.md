# Crinkle on Fedora

The package belongs in the COPR project [aaditagrawal/apps](https://copr.fedorainfracloud.org/coprs/aaditagrawal/apps/), for
Fedora 43, 44 and 45 on x86-64. Whether a version is there shows on its Builds page. To install it:

```
sudo dnf copr enable aaditagrawal/apps
sudo dnf install crinkle
```

`sudo dnf upgrade --refresh crinkle` brings the next one. A computer without a graphics driver for Vulkan needs `mesa-vulkan-drivers`,
which dnf proposes by itself.

## Release a version

1. Write the new number into `version` in `app/package.blood`, and commit.
2. `scripts/build-srpm.sh` makes `build/srpm/crinkle-VERSION-1.src.rpm` from the last commit. It needs git, curl, xz, rpm-build,
   cpio, and cargo with rustc. `RELEASE=2` packs the same version once more.
3. `scripts/check-rpm.sh build/srpm/crinkle-VERSION-1.src.rpm build/rpm` builds it for each Fedora without a network, installs the
   result in a clean container and draws `window-NN.png`. It needs podman and takes a few minutes for each. Look at the pictures.
4. `scripts/copr-publish.py build/srpm/crinkle-VERSION-1.src.rpm` compares every file with the commit, and looks whether the project still
   builds without a network for the same systems and has not seen this version. It changes nothing and needs no credentials.
5. The same with `--submit --config ~/.config/copr` uploads it once and waits for the three builds. After an error look at the
   Builds page before trying again: COPR may have the file.

Steps 2, 4 and 5 also happen on GitHub when a tag `vVERSION` is pushed (`.github/workflows/copr.yml`).

Steps 4 and 5 refuse until Crinkle's licence is decided. That takes a commit with two things: the line `app_license` in
`packaging/rpm/crinkle.spec`, and the licence's text as `packaging/licenses/crinkle.txt`. Nothing outside the commit can set it. Steps 2 and
3 work before that.

## Credentials

<https://copr.fedorainfracloud.org/api/> shows a block of text that begins with `[copr-cli]`. Save it as a file only you can read
and name it with `--config`, or put the text into the environment variable `COPR_CONFIG`. On GitHub it is the secret
`COPR_CONFIG`, next to the variable `COPR_PROJECT` with the value `aaditagrawal/apps`. It runs out after half a year.

## What is in the source RPM

COPR builds have no network, so it brings everything, 139 MB in all:

| File | What | How it is checked |
| --- | --- | --- |
| `crinkle-VERSION.tar.gz` | the commit without `bench/`, `benchbin`, `out2/` and `docs/pictures/` | against git |
| `blood-0.0.22-linux-x86_64.tar.gz` | the compiler, 132 MB, as its makers released it | `packaging/rpm/sources.txt` |
| `blood-packages-0.0.22.tar.xz` | the packages in `package.lock`, unpacked, with Blood's receipts | by Blood when packed, then `sources.txt` |
| `wgpu-native-29.0.1.1.tar.xz` | the graphics library and its crates; those only other systems need are empty | `sources.txt` |

After a change of Blood or wgpu-native, `build-srpm.sh` stops and prints the new sum. Compare Blood's with its release page before
writing it down. The same commit gives the same source RPM, byte for byte, on every machine with the same Fedora: rpm writes the
spec into it with that Fedora's macros filled in. `scripts/copr-publish.py.lock` pins what runs beside the credentials, with hashes.

The build compiles wgpu-native with Fedora's Rust and the changes in `scripts/wgpu-lean.sh`, then runs `scripts/build-linux.sh`, so the
package differs from the other Linux build in three ways:

- it runs on every x86-64 processor (`BLOOD_CPU=generic`), where the other needs Haswell, Zen or newer;
- it needs the glibc of its Fedora, and has a build id and a random address (PIE);
- there are no debug packages: Blood writes nothing a debugger could read.

When COPR adds or drops a Fedora, change `CHROOTS` in `scripts/copr-publish.py`.
