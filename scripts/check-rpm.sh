#!/bin/bash
# Builds a source RPM the way COPR does and tries the result: scripts/check-rpm.sh SRPM OUTDIR [FEDORA...]  (default 43 44 45)
# For each Fedora, one after the other: the packages it needs to build go into an image, the build runs in it without a
# network, and a clean container installs the RPM without weak dependencies and draws the window into a file.
# Writes OUTDIR/crinkle-*.fcNN.x86_64.rpm, build-NN.log and window-NN.png. Needs podman, no root.
#   CPUS=0-4              the processor threads to use
#   KEEP=1                keeps the images for the next time, while the packages to build with stay the same
set -euo pipefail
srpm=$(realpath "${1:?which source RPM}")
mkdir -p "${2:?where to}"
out=$(realpath "$2")
shift 2
[ $# -gt 0 ] || set -- 43 44 45
CPUS=${CPUS:-0-4}
box=(podman run --rm --security-opt label=disable)

for v in "$@"; do
  base=registry.fedoraproject.org/fedora:$v image=localhost/crinkle-rpm:$v
  podman build -q --security-opt label=disable -v "$srpm:/crinkle.src.rpm:ro" -t "$image" - >/dev/null <<IMAGE
FROM $base
RUN dnf -q -y install rpm-build rpmlint dnf5-plugins && dnf -q -y builddep --srpm /crinkle.src.rpm && dnf -q clean all
RUN useradd -m builder && install -d -o builder /builddir
IMAGE
  # As COPR's mock: nobody in particular, below /builddir.
  "${box[@]}" --network none --user builder -w /builddir -v "$srpm:/srpm/$(basename "$srpm"):ro" "$image" bash -c '
    set -e
    taskset -c '"$CPUS"' rpmbuild --rebuild --define "_topdir /builddir/build" /srpm/*.src.rpm >&2
    rpmlint build/RPMS/x86_64/*.rpm /srpm/*.src.rpm >&2 || true
    tar -C build/RPMS/x86_64 -c .' 2>"$out/build-$v.log" | tar -x -C "$out" ||
    { tail -40 "$out/build-$v.log" >&2; echo "check-rpm: Fedora $v did not build, see $out/build-$v.log" >&2; exit 1; }
  rpm=$(basename "$(ls -t "$out"/crinkle-*.fc"$v".x86_64.rpm | head -1)")
  "${box[@]}" -v "$out/$rpm:/$rpm:ro" "$base" bash -c '
    dnf -q -y --setopt=install_weak_deps=False install "/'"$rpm"'" >&2
    rpm -V crinkle >&2
    dnf -q -y --setopt=install_weak_deps=False install mesa-vulkan-drivers >&2 # for its driver that needs no graphics card
    useradd -m listener
    chroot --userspec=listener:listener / env HOME=/home/listener CRINKLE_OUTPUT=null \
      timeout 120 crinkle --headless-render /home/listener/window.png --frames 20 >&2
    cat /home/listener/window.png' > "$out/window-$v.png" 2>"$out/install-$v.log" && ! grep -F "wgpu error" "$out/install-$v.log" ||
    { tail -40 "$out/install-$v.log" >&2; echo "check-rpm: Fedora $v did not run, see $out/install-$v.log" >&2; exit 1; }
  [ -n "${KEEP:-}" ] || podman rmi "$image" >/dev/null
  echo "Fedora $v: $out/$rpm, $out/window-$v.png"
done
