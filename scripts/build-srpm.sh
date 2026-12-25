#!/bin/bash
# Makes the source RPM that Fedora builds Crinkle from without a network: scripts/build-srpm.sh [OUTDIR]  (default build/srpm)
# It holds a committed revision, the Blood compiler and packages, and wgpu-native with its crates; see docs/FEDORA.md.
# Needs git, curl, xz, rpmbuild, and cargo with rustc (only to collect the crates, when CACHE does not have them).
#   REF=HEAD              the revision; what is not committed stays out
#   RELEASE=1             counts packages of the same version
#   CACHE=DIR             downloads and finished bundles (default ~/.cache/crinkle-rpm/sources)
set -euo pipefail
die() { echo "build-srpm: $*" >&2; exit 1; }

mkdir -p "${1:-$(dirname "$0")/../build/srpm}"
OUT=$(cd "${1:-$(dirname "$0")/../build/srpm}" && pwd)
cd "$(dirname "$0")/.."
for tool in git curl xz rpmbuild; do command -v $tool >/dev/null || die "no $tool"; done
RELEASE=${RELEASE:-1}
[[ $RELEASE =~ ^[1-9][0-9]*$ ]] || die "RELEASE has to be a number"
commit=$(git rev-parse --verify "${REF:-HEAD}^{commit}")
epoch=$(git show -s --format=%ct "$commit")
CACHE=${CACHE:-$HOME/.cache/crinkle-rpm/sources}
mkdir -p "$CACHE"
CACHE=$(cd "$CACHE" && pwd)
work=$(mktemp -d "$OUT/.srpm.XXXXXX")
trap 'chmod -R u+w "$work"; rm -rf "$work"' EXIT
mkdir "$work/sources" "$work/home"

# Everything below follows the revision, not the folder this script lies in. What the package does not need stays out: the
# comparison with other players, and the pictures and a program that were committed once. LEFT_OUT in scripts/copr-publish.py
# names the same.
archive() {
  git archive --prefix="$1" "$commit" -- . ':(exclude)bench' ':(exclude)benchbin' ':(exclude)out2' ':(exclude)docs/pictures'
}
archive "" | tar -x -C "$work" --one-top-level=tree
tree=$work/tree
version=$(sed -nE 's/^ *version: *"([0-9.]+)".*/\1/p' "$tree/app/package.blood" | head -1)
[ -n "$version" ] || die "app/package.blood has no version"
blood=$(sed -nE 's/^ *toolchain: *"([0-9.]+)".*/\1/p' "$tree/workspace.blood")
. "$tree/scripts/wgpu-lean.sh"

# checked NAME: whether the cache has NAME as packaging/rpm/sources.txt wants it.
pins=$tree/packaging/rpm/sources.txt
hash_of() { case $1 in *.tar) xz -dc "$CACHE/$1.xz" ;; *) cat "$CACHE/$1" ;; esac | sha256sum | cut -d' ' -f1; }
checked() { grep -qxF "$(hash_of "$1" 2>/dev/null)  $1" "$pins"; }
verify() { checked "$1" || die "$1 is not what packaging/rpm/sources.txt says, but $(hash_of "$1")"; }
# pack NAME: the folder NAME in $work, the same bytes wherever it was made.
pack() {
  tar -C "$work" --sort=name --owner=0 --group=0 --numeric-owner --mode=u=rwX,go=rX --mtime=@0 --format=gnu -c "$1" |
    xz -9 -T1 > "$CACHE/$2.xz"
}

toolchain=blood-$blood-linux-x86_64.tar.gz
if ! checked "$toolchain"; then
  curl -fsSL -A music-client/1.0 -o "$CACHE/$toolchain" "https://github.com/anomalyco/blood/releases/download/v$blood/$toolchain"
fi
verify "$toolchain"

packages=blood-packages-$blood.tar
if ! checked "$packages"; then
  # Blood checks every package against package.lock as it fetches. The builds then need the unpacked packages and the
  # receipts beside them, not the copy of the repository they came from.
  mkdir "$work/blood"
  tar -xzf "$CACHE/$toolchain" -C "$work/blood"
  (cd "$tree" && env -u BLOOD_OFFLINE HOME="$work/home" BLOOD_PKG_CACHE="$work/blood-packages" "$work/blood/blood" pkg fetch)
  rm -rf "$work"/blood-packages/{git,ffi-symbols}
  pack blood-packages "$packages"
fi
verify "$packages"

wgpu=wgpu-native-${WGPU_TAG#v}.tar
if ! checked "$wgpu"; then
  for tool in cargo rustc; do command -v $tool >/dev/null || die "no $tool"; done
  git clone -q -c advice.detachedHead=false --depth 1 -b "$WGPU_TAG" https://github.com/gfx-rs/wgpu-native "$work/clone"
  [ "$(git -C "$work/clone" rev-parse HEAD)" = "$WGPU_COMMIT" ] || die "wgpu-native $WGPU_TAG is no longer $WGPU_COMMIT"
  git -C "$work/clone" submodule update -q --init --depth 1 ffi/webgpu-headers
  mkdir "$work/wgpu-native"
  cp -R "$work"/clone/{Cargo.toml,Cargo.lock,build.rs,src,ffi,LICENSE.MIT,LICENSE.APACHE} "$work/wgpu-native/"
  rm -rf "$work"/wgpu-native/ffi/webgpu-headers/{.git,tests,doc}
  crates=$work/wgpu-native/vendor
  # From here, so that neither the settings nor the toolchain file of the clone have a say.
  (
    cd "$work"
    cargo vendor -q --locked --versioned-dirs --manifest-path wgpu-native/Cargo.toml "$crates" >/dev/null
    cargo tree --locked --manifest-path wgpu-native/Cargo.toml --target x86_64-unknown-linux-gnu -e normal,build \
      "${WGPU_FEATURES[@]}" --prefix none -f '{p}' | sed -E 's/^([^ ]+) v([^ ]+).*/\1-\2/' | sort -u > used
  )
  for crate in "$crates"/*/; do
    crate=${crate%/}
    # Cargo wants to see every crate of the lock file. Those for other systems and features stay as a name only:
    # 160 MB less to unpack, most of it Windows.
    if ! grep -qxF "$(basename "$crate")" "$work/used"; then
      find "$crate" -mindepth 1 -maxdepth 1 ! -name Cargo.toml ! -name .cargo-checksum.json -exec rm -rf {} +
      mkdir "$crate/src"
      : > "$crate/src/lib.rs"
    fi
    # The file above, and scripts/wgpu-lean.sh later, change what is listed here. The checksum of this bundle stands for all.
    sed -i -E 's/.*("package":"[0-9a-f]{64}").*/{"files":{},\1}/' "$crate/.cargo-checksum.json"
  done
  pack wgpu-native "$wgpu"
fi
verify "$wgpu"

archive "crinkle-$version/" | gzip -9n > "$work/sources/crinkle-$version.tar.gz"
cp "$CACHE/$toolchain" "$CACHE/$packages.xz" "$CACHE/$wgpu.xz" "$work/sources/"
spec=$work/crinkle.spec
fill() { sed -i -E "s|^(%global $1) .*|\1 $2|" "$spec"; grep -qxF "%global $1 $2" "$spec" || die "crinkle.spec has no line for $1"; }
cp "$tree/packaging/rpm/crinkle.spec" "$spec"
fill app_version "$version"
fill app_release "$RELEASE"
fill commit "$commit"
fill commit_day "$(LC_ALL=C date -u -d "@$epoch" '+%a %b %d %Y')"
touch -d "@$epoch" "$spec" "$work"/sources/*

# In a user namespace the files belong to root, and neither the name of this user nor of this machine gets in.
root=(); [ "$(id -u)" = 0 ] || root=(unshare -r)
cd "$work" # rpm writes these folders into the header, so they have no names of this machine either
SOURCE_DATE_EPOCH=$epoch "${root[@]}" rpmbuild --quiet -bs crinkle.spec --undefine dist \
  --define "_sourcedir sources" --define "_srcrpmdir out" --define "_builddir build" \
  --define "_buildhost localhost" --define "use_source_date_epoch_as_buildtime 1"
mv "$work"/out/*.src.rpm "$OUT/"
echo "$OUT/crinkle-$version-$RELEASE.src.rpm from $commit, $(du -k "$OUT/crinkle-$version-$RELEASE.src.rpm" | cut -f1) KB"
