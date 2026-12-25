"""Picks what to play and what to type, from the server, the same for both apps. Nothing here is
printed or put in a result, because the library belongs to somebody."""
import hashlib
import http.client
import json
import os
import pathlib
import secrets
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request

import numpy as np

SERVER = os.environ.get("BENCH_SERVER", "")
USER = os.environ.get("BENCH_USER", "guest")
PASSWORD = os.environ.get("BENCH_PASSWORD", "guest")
QUIET_BELOW = 1e-4  # -80 dBFS: quieter than this is silence, everywhere in this folder
WORDS = "love night light heart fire dance river summer golden blue rain dream home world time dark moon star road girl".split()


def _get(path, head=None, **q):
    salt = secrets.token_hex(6)
    q |= {"u": USER, "s": salt, "t": hashlib.md5((PASSWORD + salt).encode()).hexdigest(), "v": "1.16.1", "c": "bench", "f": "json"}
    r = urllib.request.Request(f"{SERVER}/rest/{path}?{urllib.parse.urlencode(q)}", headers={"User-Agent": "music-client/1.0"} | (head or {}))
    for wait in (2, 8, 20, None):  # a server or a line may drop one question of many; that says nothing about the apps
        try:
            with urllib.request.urlopen(r, timeout=30) as f:
                return f.read()
        except urllib.error.HTTPError:
            raise
        except OSError:
            if wait is None:
                raise
            time.sleep(wait)


def ask(path, **q):
    got = json.loads(_get(path, **q))["subsonic-response"]
    if got["status"] != "ok":
        raise RuntimeError(f"{path} failed: code {got['error']['code']}")
    return got


def answer_time():
    """Seconds the server takes for the smallest question on an open line, which is one round trip of either app."""
    u = urllib.parse.urlsplit(SERVER)
    line = (http.client.HTTPSConnection if u.scheme == "https" else http.client.HTTPConnection)(u.netloc, timeout=10)
    took = []
    try:
        for _ in range(4):
            t = time.monotonic()
            line.request("GET", f"{u.path}/rest/ping?f=json&v=1.16.1&c=bench", headers={"User-Agent": "music-client/1.0"})
            line.getresponse().read()
            took.append(time.monotonic() - t)
        return sorted(took[1:])[1]  # the first one opened the line
    except (OSError, http.client.HTTPException):
        return None
    finally:
        line.close()


def decode(raw):
    """Mono float samples at 48 kHz."""
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", "-", "-ac", "1", "-ar", "48000", "-f", "f32le", "-"], input=raw, capture_output=True)
    return np.frombuffer(p.stdout, np.float32)


def head_of(song, audio=150_000):
    """The start of a FLAC file without the pictures in its header, which can be a megabyte each."""
    part = lambda at, n: _get("stream", head={"Range": f"bytes={at}-{at + n - 1}"}, id=song["id"], format="raw")
    raw, base, at = part(0, 8192), 0, 4
    if raw[:4] != b"fLaC":
        return b""
    info = raw[8:42]
    for _ in range(64):
        if at + 4 > base + len(raw):
            raw, base = part(at, 8192), at
        kind, size = raw[at - base], int.from_bytes(raw[at - base + 1:at - base + 4])
        at += 4 + size
        if kind & 0x80:
            break
    return b"fLaC\x80\0\0\x22" + info + part(at, audio)


def lead_in(song):
    """Milliseconds of silence at the head of a song, so they aren't blamed on the player."""
    x = np.abs(decode(head_of(song)))
    loud = np.flatnonzero(x > QUIET_BELOW)
    # A long lead or a fade-in makes the first audible sample a matter of opinion: no good as a stopwatch.
    firm = np.flatnonzero(x > 100 * QUIET_BELOW)
    if not len(loud) or not len(firm) or firm[0] > 48 * 200 or firm[0] - loud[0] > 48 * 30:
        return None
    return round(float(loud[0]) / 48, 1)


def once(name, make):
    """Both apps get the same choice, and the server is asked for it once per login. The note lives in the user's
    runtime folder: private, in memory, gone at logout."""
    note = pathlib.Path(os.environ["XDG_RUNTIME_DIR"]) / f"crinkle-bench-{name}.json"
    try:
        return json.loads(note.read_text())
    except (OSError, ValueError):
        got = make()
        with open(os.open(note, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w") as f:
            json.dump(got, f)
        return got


def album():
    return once("album", find_album)


def words():
    return once("words", find_words)


def find_album(want=5):
    """One FLAC album with `want` tracks on its first screen that start firmly, found the same way every time."""
    looked = 0
    every = ask("getAlbumList2", type="alphabeticalByName", size=500)["albumList2"]["album"]
    for a in sorted(every, key=lambda a: a["id"]):
        # The name must lead a search to this album alone: Crinkle is driven by typing it. With 11 songs its page is long
        # enough to roll the first eight into view.
        if not 11 <= a.get("songCount", 0) <= 40 or not 6 <= len(a["name"]) <= 30 or not (a["name"].isascii() and a["name"].replace(" ", "").isalpha()):
            continue
        found = ask("search3", query=a["name"], artistCount=5, albumCount=5, songCount=0).get("searchResult3", {})
        if found.get("artist") or [x["id"] for x in found.get("album", [])] != [a["id"]]:
            continue
        songs = ask("getAlbum", id=a["id"])["album"]["song"][:8]
        good = [s | {"row": i} for i, s in enumerate(songs)
                if s.get("suffix") == "flac" and 100 <= s.get("duration", 0) <= 420 and s.get("samplingRate", 0) in (44100, 48000)]
        if len(good) < want or len({s.get("discNumber", 1) for s in songs}) > 1:
            continue
        looked += 1
        for i, s in enumerate(good):
            s["lead_ms"] = lead_in(s) if len(good) - i + sum(g.get("lead_ms") is not None for g in good[:i]) >= want else None
        good = [s for s in good if s["lead_ms"] is not None]
        rows = {s["row"] for s in good[:want]}
        # A song to leave the player on: neither it nor the one after it is ever measured.
        park = next((i for i in range(len(songs)) if not {i, i + 1} & rows), None)
        if len(good) >= want and park is not None:
            return {"id": a["id"], "name": a["name"], "park": park, "songs": [{k: s[k] for k in ("id", "row", "duration", "lead_ms")} for s in good[:want]]}
        if looked >= 20:
            break
    raise RuntimeError("no album in the library suits the sound tests")


def find_words(n=6):
    """Words whose last letter changes the top of the results, so a new answer can be seen on the screen. Crinkle has
    room for artists and albums there, Feishin for albums first: so other artists must come, and albums or songs."""
    def top(w):
        got = ask("search3", query=w, artistCount=4, albumCount=4, songCount=4).get("searchResult3", {})
        return [[x["id"] for x in got.get(kind, [])] for kind in ("artist", "album", "song")]

    good = []
    for w in WORDS:
        full, less = top(w), top(w[:-1])
        if set(full[0]) != set(less[0]) and full[1:] != less[1:]:
            good.append(w)
        if len(good) == n:
            return good
    raise RuntimeError("too few words tell results apart")


def opening(song):
    """The first seconds, decoded, to tell this song's sound from any other."""
    return decode(head_of(song, 1_200_000))


def whole(song):
    """The decoded song, to recognise which part of it is heard after a seek."""
    return decode(_get("stream", id=song["id"], format="raw"))
