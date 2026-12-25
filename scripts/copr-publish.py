#!/usr/bin/env -S uv run --locked --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["copr==2.10"]
# [tool.uv]
# no-build-isolation-package = ["copr"]
# ///
# copr comes as source only. Without isolation it is built with the setuptools from copr-publish.py.lock, not with the newest.
# After a change above: uv lock --script scripts/copr-publish.py
"""Uploads one source RPM from scripts/build-srpm.sh to COPR, once: scripts/copr-publish.py SRPM [--submit]

Without --submit it only checks the file and the project, and needs no credentials. With it, they come from the file
--config names, or from the environment variable COPR_CONFIG, which holds the text of such a file (as copr-cli reads
it: https://copr.fedorainfracloud.org/api/). They are never printed. docs/FEDORA.md has the whole way.
"""

import argparse
import configparser
import hashlib
import json
import lzma
import os
import re
import subprocess
import tarfile
import tempfile
import time
import urllib.parse
import urllib.request
from pathlib import Path

COPR = "https://copr.fedorainfracloud.org"
OWNER, PROJECT = "aaditagrawal", "apps"
CHROOTS = ["fedora-43-x86_64", "fedora-44-x86_64", "fedora-45-x86_64"]
FINISHED = {"succeeded", "failed", "canceled", "skipped", "forked"}
REPO = Path(__file__).resolve().parent.parent
SPEC = "packaging/rpm/crinkle.spec"
# The text of Crinkle's own licence. Publishing under one cannot be taken back, so both it and the line in the spec are committed first.
LICENCE = "packaging/licenses/crinkle.txt"
# What scripts/build-srpm.sh keeps out of the source.
LEFT_OUT = ("bench/", "benchbin", "out2/", "docs/pictures/")
# The lines at the top of the spec that scripts/build-srpm.sh fills in.
FILLED = re.compile(r"^%global (app_version|app_release|commit|commit_day) .*$", re.MULTILINE)


def need(condition, message):
    if not condition:
        raise SystemExit(f"copr-publish: {message}")


def run(*command, **more):
    done = subprocess.run(command, check=False, capture_output=True, **more)
    need(done.returncode == 0, f"{command[0]} {command[1]} failed: {done.stderr.decode(errors='replace').strip()}")
    return done.stdout


def sha256(file):
    return hashlib.file_digest(file, "sha256").hexdigest()


def check_srpm(srpm, folder):
    """Compares everything in the source RPM with the commit it names, and answers its version-release."""
    fields = "%{NAME}\n%{VERSION}\n%{RELEASE}\n%{SOURCEPACKAGE}\n%{LICENSE}\n"
    name, version, release, is_source, licence = run("rpm", "-qp", "--qf", fields, srpm).decode().splitlines()
    need(name == "crinkle" and is_source == "1", "this is no source RPM of crinkle")
    need(re.fullmatch(r"\d+(\.\d+)+", version) and re.fullmatch(r"[1-9]\d*", release), "strange version or release")

    with open(folder / "all.cpio", "wb") as out:
        subprocess.run(["rpm2cpio", srpm], stdout=out, check=True)
    with open(folder / "all.cpio", "rb") as cpio:
        run("cpio", "-idm", "--quiet", "--no-absolute-filenames", stdin=cpio, cwd=folder)
    (folder / "all.cpio").unlink()
    spec = (folder / "crinkle.spec").read_text()
    commit = re.search(r"^%global commit ([0-9a-f]{40})$", spec, re.MULTILINE)
    need(commit, "the spec names no commit")
    commit = commit[1]

    def committed(path):
        return run("git", "-C", REPO, "show", f"{commit}:{path}").decode()

    in_git = committed(SPEC)
    ours = re.search(r"^%global app_license (.+)$", in_git, re.MULTILINE)
    need(ours and "UNDECIDED" not in ours[1], f"Crinkle's own licence is not decided: app_license in {SPEC} of {commit[:9]}")
    need(FILLED.sub("", spec) == FILLED.sub("", in_git), "the spec is not the committed one")
    need(f'version: "{version}"' in committed("app/package.blood"), "app/package.blood has another version")
    source = f"crinkle-{version}.tar.gz"
    pins = {}
    for line in committed("packaging/rpm/sources.txt").splitlines():
        if line and not line.startswith("#"):
            digest, file = line.split()
            pins[file + ".xz" if file.endswith(".tar") else file] = digest
    need({p.name for p in folder.iterdir()} == {"crinkle.spec", source, *pins}, "other files than expected inside")
    for file, digest in pins.items():
        with (lzma.open if file.endswith(".xz") else open)(folder / file, "rb") as data:
            need(sha256(data) == digest, f"{file} is not what packaging/rpm/sources.txt says")
    # Every file of the source, against what git has: names, modes and contents.
    blobs = {}
    for line in run("git", "-C", REPO, "ls-tree", "-rz", commit).decode().split("\0")[:-1]:
        about, path = line.split("\t", 1)
        if not path.startswith(LEFT_OUT):
            blobs[path] = about.split()
    need(LICENCE in blobs and committed(LICENCE).strip(), f"the commit lacks the text of Crinkle's own licence, {LICENCE}")
    seen = set()
    with tarfile.open(folder / source) as tar:
        for member in tar:
            if member.isdir():
                continue
            path = member.name.removeprefix(f"crinkle-{version}/")
            need(member.isfile() and path in blobs, f"{path} is not in the commit, or does not belong in the source")
            mode, _, blob = blobs[path]
            data = tar.extractfile(member).read()
            same = hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest() == blob
            need(same and bool(member.mode & 0o100) == (mode == "100755"), f"{path} differs from the commit")
            seen.add(path)
    need(seen == set(blobs), f"files of the commit are missing: {', '.join(sorted(set(blobs) - seen))}")
    with open(srpm, "rb") as file:
        print(f"crinkle {version}-{release} from {commit}\nlicence {licence}\nsha256  {sha256(file)}")
    return f"{version}-{release}"


def ask(path, **query):
    request = urllib.request.Request(
        f"{COPR}/api_3/{path}?{urllib.parse.urlencode(query)}", headers={"User-Agent": "music-client/1.0"}
    )
    with urllib.request.urlopen(request, timeout=60) as answer:
        return json.load(answer)


def check_project(version):
    """The project still builds without a network, for the same systems, and has not seen this version."""
    project = ask("project", ownername=OWNER, projectname=PROJECT)
    need(project["enable_net"] is False, "the project gives builds a network now")
    need(set(project["chroot_repos"]) == set(CHROOTS), f"the project builds for {', '.join(sorted(project['chroot_repos']))}")
    offset = 0
    while page := ask("build/list", ownername=OWNER, projectname=PROJECT, limit=100, offset=offset)["items"]:
        for build in page:
            package = build.get("source_package") or {}
            name, its = package.get("name"), package.get("version")
            need(name and its or build["state"] in FINISHED, f"build {build['id']} has not said yet what it is, try again later")
            need(
                (name, its) != ("crinkle", version),
                f"build {build['id']} ({build['state']}) has this version already; raise RELEASE",
            )
        offset += len(page)
    print(f"{OWNER}/{PROJECT}: no network, {', '.join(CHROOTS)}, no {version} yet")


def credentials(path):
    text = Path(path).read_text() if path else os.environ.get("COPR_CONFIG", "")
    need(text.strip(), "--submit needs --config FILE or COPR_CONFIG")
    parser = configparser.ConfigParser(interpolation=None)
    try:
        parser.read_string(text)
        found = dict(parser["copr-cli"])
    except (configparser.Error, KeyError):
        found = {}
    # Without the reason: it could quote the file.
    need(all(found.get(k) for k in ("login", "token", "username")), "the COPR configuration cannot be read")
    need(found.get("copr_url", "").rstrip("/") == COPR, f"the COPR configuration is not for {COPR}")
    return {**found, "copr_url": COPR}


def submit(srpm, config):
    from copr.v3 import Client

    # One attempt: after an error the server may have taken the file all the same, and a second one would build twice.
    client = Client({**config, "connection_attempts": 1})
    try:
        build = client.build_proxy.create_from_file(
            OWNER, PROJECT, str(srpm), buildopts={"chroots": CHROOTS, "enable_net": False}
        )
        return int((build[0] if isinstance(build, list) else build)["id"])
    except Exception as error:  # noqa: BLE001 - its text could hold what was sent
        raise SystemExit(
            f"copr-publish: the upload was not confirmed ({type(error).__name__}). Look at {COPR}/coprs/{OWNER}/{PROJECT}/builds/ first; "
            "nothing was sent twice."
        ) from None


def wait(build, minutes):
    print(f"{COPR}/coprs/build/{build}/", flush=True)
    end, before = time.monotonic() + minutes * 60, None
    while True:
        try:
            state = ask(f"build/{build}")["state"]
            chroots = {c["name"]: c["state"] for c in ask("build-chroot/list", build_id=build)["items"]}
        except (OSError, ValueError):  # asking again is harmless
            state, chroots = "unknown", {}
        if state != "unknown" and (state, chroots) != before:
            before = (state, chroots)
            print(f"{state}: " + ", ".join(f"{name} {chroots[name]}" for name in sorted(chroots)), flush=True)
        if state in FINISHED:
            need(
                state == "succeeded" and set(chroots) == set(CHROOTS) and set(chroots.values()) == {"succeeded"},
                "not built everywhere",
            )
            return
        need(time.monotonic() < end, "still building; the page above shows the rest")
        time.sleep(30)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("srpm", type=Path)
    how = parser.add_mutually_exclusive_group()
    how.add_argument("--dry-run", action="store_true", help="only check (the default)")
    how.add_argument("--submit", action="store_true", help="check, upload and wait")
    parser.add_argument("--config", type=Path, metavar="FILE", help="COPR credentials")
    parser.add_argument("--minutes", type=int, default=240, help="how long to wait for the builds")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as folder:
        # A copy of its own, so that what was checked is what goes out.
        srpm = Path(folder, args.srpm.name)
        srpm.write_bytes(args.srpm.read_bytes())
        inside = Path(folder, "inside")
        inside.mkdir()
        version = check_srpm(srpm.resolve(), inside)
        config = credentials(args.config) if args.submit else None
        check_project(version)
        if not args.submit:
            print("Nothing was sent. --submit uploads it.")
            return
        build = submit(srpm, config)
    wait(build, args.minutes)


if __name__ == "__main__":
    main()
