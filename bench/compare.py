# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy>=2", "websockets>=14"]
# ///
"""Feishin and Crinkle, measured the same way from the outside.

  uv run bench/compare.py prepare            once per app: sign in, set up, keep that state as the template
  uv run bench/compare.py all                every scenario for both apps, turn by turn; writes bench/results/
  uv run bench/compare.py SCENARIO [--app feishin|crinkle] [--runs N] [--input real]
  uv run bench/compare.py report FILE        the medians side by side

Scenarios: cold warm memory cpu scroll pages search click seek size. Each prints one line of JSON per app.
"""
import argparse
import fcntl
import json
import os
import pathlib
import platform
import signal
import statistics
import subprocess
import sys
import threading
import time

import numpy as np

import library
from apps import APPS, PAGES, TOOLS
from ear import RATE, Ear, audible, began, heard_from
from stage import SCREEN, Stage
from x11 import Eye, Repaints

HERE = pathlib.Path(__file__).resolve().parent
SPEED = 10_000  # points a second while scrolling: 15 to 18 screens
SIGN, DETAIL = 2000, 200  # changed points that count as an answer, and as something still missing: a dark song cover has under 400
SCENARIOS = ("size", "cold", "warm", "memory", "cpu", "scroll", "pages", "search", "click", "seek")


def ms(x):
    return None if x is None else round(x * 1000, 1)


def spread(values):
    """Median and spread of the samples that exist; how many are missing is said, never hidden."""
    v = sorted(x for x in values if x is not None)
    if not v:
        return {"n": 0, "missing": len(values)}
    q = statistics.quantiles(v, n=4, method="inclusive") if len(v) > 1 else [v[0]] * 3
    r = lambda x: round(float(x), 3)
    return {"median": r(statistics.median(v)), "p25": r(q[0]), "p75": r(q[2]), "min": r(v[0]), "max": r(v[-1]), "n": len(v), "missing": len(values) - len(v)}


# Watching the screen.

def differ(a, b, by=12):
    """The share of points that changed."""
    return float((np.abs(a.astype(np.int16) - b) > by).mean())


def points(eye, a, b):
    """How many points of the screen changed. A count, because the areas of the two apps differ in size."""
    return int((np.abs(a.astype(np.int16) - b) > 12).sum()) * eye.step ** 2


def film(eye, until, frames, still=None):
    """Adds (time, picture) to `frames` whenever the picture changed. With `still`, stops once nothing moved that long."""
    while (now := time.monotonic()) < until:
        f = eye.look().astype(np.uint8)
        if not frames or not np.array_equal(f, frames[-1][1]):
            frames.append((time.monotonic(), f))
        elif still and len(frames) > 1 and f.std() > 4 and now - frames[-1][0] > still:
            break
        time.sleep(0.002)


def arrived(eye, frames):
    """Since when the picture has been the one it ended with, down to the last small cover."""
    end = frames[-1][1]
    i = next(i for i in range(len(frames), 0, -1) if i == 1 or points(eye, frames[i - 2][1], end) > DETAIL)
    return frames[i - 1][0]


def response(eye, act, secs):
    """Does `act` and films one region for `secs`, and on until it has stood still for a second: when it first changed,
    and when it had reached the picture it ended with."""
    before = eye.look().astype(np.uint8)
    frames = [(0.0, before)]
    t = act()
    film(eye, t + secs, frames)
    while time.monotonic() < min(frames[-1][0] + 1, t + 10):
        film(eye, time.monotonic() + 0.1, frames)
    first = next((at - t for at, f in frames[1:] if at >= t and points(eye, f, before) > SIGN), None)
    return first, None if first is None else max(arrived(eye, frames) - t, first)


# The scenarios. Each returns raw samples by name.

def drop_from_memory(paths):
    """Puts files out of the page cache, as after a restart. Files in use by another program stay."""
    left = total = 0
    os.sync()
    for top in paths:
        for f in ([top] if top.is_file() else top.rglob("*")):
            if f.is_symlink() or not f.is_file():
                continue
            fd = os.open(f, os.O_RDONLY)
            os.posix_fadvise(fd, 0, 0, os.POSIX_FADV_DONTNEED)
            os.close(fd)
    for top in paths:
        files = [str(f) for f in ([top] if top.is_file() else top.rglob("*")) if f.is_file() and not f.is_symlink()]
        for i in range(0, len(files), 200):
            out = subprocess.run(["fincore", "-b", "-n", "-r", "-o", "res,size", *files[i:i + 200]], capture_output=True, text=True).stdout
            for row in out.splitlines():
                left, total = left + int(row.split()[0]), total + int(row.split()[1])
    return round(left / 1e6, 1), round(total / 1e6, 1)


def start(app, o, cold):
    first, settled, left, seen, answer = [], [], [], [], []
    app.reset()
    app.start()  # once unwatched, so both temperatures measure an ordinary later start
    app.settle()
    app.stage.stop_app()
    for i in range(o.runs):
        if cold:
            left.append(drop_from_memory([*app.paths, app.profile]))
        answer.append(ms(library.answer_time()))
        eye = Eye(app.stage.display, step=4)
        blank = eye.look()
        t, frames = app.start(), []
        film(eye, t + 15, frames, still=3)
        eye.close()
        end = frames[-1][1]
        first.append(next((ms(at - t) for at, f in frames if differ(f, blank) > 0.02 and f.std() > 4), None))
        moves = [at - t for (at, f), (_, g) in zip(frames[1:], frames) if differ(g, end) > 0.02]
        settled.append(ms(moves[-1]) if moves else None)
        seen.append(round(float(end.std()), 1))
        app.stage.stop_app()
        if o.pictures:
            o.pictures.mkdir(parents=True, exist_ok=True)
            for what, at in (("first", first[-1]), ("settled", settled[-1])):
                f = next((g for u, g in frames if at is not None and ms(u - t) >= at), end)
                (o.pictures / f"{app.name}-{'cold' if cold else 'warm'}-{i}-{what}.pgm").write_bytes(b"P5 %d %d 255\n" % f.shape[::-1] + f.tobytes())
    out = {"first_content_ms": first, "settled_ms": settled, "server_answer_ms": answer}
    note = {"contrast_at_the_end": seen}
    if cold:
        note["mb_left_in_page_cache_of_total"] = left
    return out, note


def tour(app, album):
    """The same walk for both: every page, the same distance scrolled on each, one album, home."""
    app.song_page_top()
    notch = app.points_per_notch()
    for page, points in (("albums", 5000), ("artists", 5000), ("songs", 20000)):
        app.tab(page)
        app.settle(1.0, 8)
        app.wheel_at(1000 if app.name == "feishin" else 600, 450)
        app.roll(points, 5000, notch)
        app.settle(1.0, 5)
    app.open_album(album)
    app.tab("home")
    app.settle(1.0, 6)


def memory(app, o):
    album, got, note = library.album(), {}, {}
    for _ in range(o.runs):
        app.reset()
        app.start()
        app.ready()
        at_start = app.stage.memory()
        tour(app, album)
        time.sleep(8)
        m = app.stage.memory()
        for k, v in {"after_start_pss_mb": at_start["pss_mb"], "pss_mb": m["pss_mb"], "gpu_mb": m["gpu_mb"], "pss_and_gpu_mb": round(m["pss_mb"] + m["gpu_mb"], 1), "processes": m["processes"]}.items():
            got.setdefault(k, []).append(v)
        app.stage.stop_app()
    return got, note


def cpu(app, o):
    """Share of one core, in windows of 4 s, on the home page after the tour: silent, playing, and playing with
    the visualiser put away. What the X server spends meanwhile, mostly on showing the app's pictures, is counted apart."""
    album = library.album()
    app.reset()
    ear = Ear(app.stage)
    try:
        app.start()
        app.ready()
        full = app.full_volume()
        tour(app, album)
        time.sleep(8)

        def windows(n):
            out = []
            for _ in range(n):
                c, x, t = app.stage.cpu(), proc_cpu(app.stage.xvnc.pid), time.monotonic()
                time.sleep(4)
                d = time.monotonic() - t
                out.append((round(100 * (app.stage.cpu() - c) / d, 2), round(100 * (proc_cpu(app.stage.xvnc.pid) - x) / d, 2)))
            return [a for a, _ in out], [b for _, b in out]

        rest, rest_x = windows(4)
        app.open_album(album)
        song = album["songs"][-1]
        heard = ear.first_sound(app.play_row(song["row"]))
        app.tab("home")
        time.sleep(6)
        moves = [app.board_moves()]
        if app.board and moves[0] < 10:
            raise RuntimeError(f"the visualiser isn't on the screen: {moves[0]} pictures a second in its place")
        play, play_x = windows(4)
        plain, plain_x = play, play_x  # an app without a visualiser on this page is measured once for both
        if app.fold_visualiser():
            time.sleep(1)
            moves.append(app.board_moves())
            if moves[1]:
                raise RuntimeError("the visualiser wasn't put away")
            plain, plain_x = windows(4)
        x, _ = ear.since(time.monotonic() - 1)
        sounding = bool(np.abs(x).max() > 1e-4)
        app.toggle()
    finally:
        ear.close()
    if heard is None or not sounding:
        play = plain = play_x = plain_x = [None] * len(play)  # nothing was heard, so this isn't the cost of playing
    return ({"rest_percent": rest, "playing_percent": play, "playing_no_visualiser_percent": plain,
             "screen_server_rest_percent": rest_x, "screen_server_playing_percent": play_x, "screen_server_playing_no_visualiser_percent": plain_x},
            {"full_volume": full, "visualiser_pictures_per_s": moves})


def proc_cpu(pid):
    f = open(f"/proc/{pid}/stat").read().rsplit(")", 1)[1].split()
    return (int(f[11]) + int(f[12])) / os.sysconf("SC_CLK_TCK")


def scroll(app, o):
    """The wheel, turned so that the list moves `SPEED` points a second, until it stops moving or for `--secs`."""
    app.reset()
    app.start()
    app.ready()
    app.song_page_top()
    notch = app.points_per_notch()
    eye, eyes = Eye(app.stage.display, app.centre, 4), Repaints(app.stage.display)
    top, stop, ended = eye.look().astype(np.uint8), threading.Event(), threading.Event()
    frames, look_at = [(time.monotonic(), top)], 0.0
    c0, t0 = app.stage.cpu(), time.monotonic()
    moved = [t0, c0]  # when the list last moved, and the processor time by then

    def moving():
        """Films the page. A list that moves changes most of its width and height; a late cover only its column, the light
        under the pointer only its row."""
        nonlocal look_at
        now = time.monotonic()
        if now > look_at:
            look_at = now + 0.02
            f = eye.look().astype(np.uint8)
            if not np.array_equal(f, frames[-1][1]):
                new = np.abs(f.astype(np.int16) - frames[-1][1]) > 12
                frames.append((now, f))
                if all(len(at := np.flatnonzero(new.any(side))) and at[-1] - at[0] > new.shape[1 - side] / 2 for side in (0, 1)):
                    moved[:] = now, app.stage.cpu()
            if now - moved[0] > 1:
                ended.set()
                stop.set()
        return not stop.is_set()

    hand = threading.Thread(target=lambda: app.roll(float("inf"), SPEED, notch, moving))
    hand.start()
    times = eyes.watch(t0 + o.secs, stop)
    stop.set()
    hand.join()
    t1, c1 = moved
    times = [t for t in times if t <= t1]
    gaps = np.diff([t for t in times if t > t0 + 0.2]) * 1000
    film(eye, time.monotonic() + 10, frames, still=2)
    if differ(top, frames[-1][1]) <= 0.02:
        raise RuntimeError("the list never moved")
    late = round(100 * float((gaps > 25).mean()), 2) if len(gaps) else None
    return ({"frame_ms": [round(float(g), 2) for g in gaps], "p95_ms": [pct(gaps, 95)], "p99_ms": [pct(gaps, 99)], "worst_ms": [pct(gaps, 100)],
             "late_frames_percent": [late], "cpu_ms_per_frame": [round(1000 * (c1 - c0) / max(len(times), 1), 2)],
             "content_complete_after_stop_ms": [ms(max(arrived(eye, frames) - t1, 0))]},
            {"points_per_notch": notch, "points_per_s": SPEED, "late_means_over_ms": 25, "frames_per_s": round(len(times) / (t1 - t0), 1), "cpu_percent": round(100 * (c1 - c0) / (t1 - t0), 1),
             "seconds": round(t1 - t0, 1), "came_to_the_end": ended.is_set(), "share_of_list": app.scrolled()})


def pct(x, p):
    return round(float(np.percentile(x, p)), 2) if len(x) else None


def pages(app, o):
    app.reset()
    app.start()
    app.ready()
    eye, got = Eye(app.stage.display, app.centre, 3), {"changed_ms": [], "done_ms": [], "first_visit_changed_ms": [], "first_visit_done_ms": []}
    by_page = {p: [] for p in PAGES}
    for lap in range(o.runs):
        for p in PAGES:
            first, done = response(eye, lambda: app.tab(p), 2.2)
            pre = "" if lap else "first_visit_"
            got[pre + "changed_ms"].append(ms(first))
            got[pre + "done_ms"].append(ms(done))
            by_page[p].append(ms(done))
    return got, {"done_ms_by_page": by_page}


def search(app, o):
    """The last letter of a word, typed once the results for the letters before it stand still."""
    words = library.words()
    app.reset()
    app.start()
    app.ready()
    app.hands.move(30, 2)  # off the results, or what comes up under the pointer lights up on top of it
    eye, got = Eye(app.stage.display, app.results, 3), {"changed_ms": [], "done_ms": []}
    for w in words:
        app.open_search()
        for c in w[:-1]:
            app.key(c)
            time.sleep(0.12)
        app.settle(1.0, 6)
        first, done = response(eye, lambda: app.key(w[-1]), 2.5)
        got["changed_ms"].append(ms(first))
        got["done_ms"].append(ms(done))
        app.close_search()
        time.sleep(0.6)
    return got, {}


def sound_ready(app, album):
    """A fresh start without any cached song, at full volume, on the album's page. Crinkle keeps its queue on the
    server and fetches the song it left off at when it starts, so it is first left on one that is not measured."""
    app.reset()
    if app.restores_queue:
        app.start()
        app.ready()
        app.open_album(album)
        app.play_row(album["park"])
        time.sleep(4)
        app.toggle()
        time.sleep(4)
        app.stage.stop_app()
    for p in app.song_cache():
        subprocess.run(["rm", "-rf", "--", str(p)], check=True)
    app.start()
    app.ready()
    full = app.full_volume()
    app.open_album(album)
    return full


def click(app, o):
    """Row clicked to the clicked song's first audible sample. The recording is compared
    with the song, because sound alone proves little: the one before may come up again. Songs go bottom to top, so no
    player can have fetched the next one ahead. Then the same songs again, which both could have kept."""
    album = library.album()
    songs = album["songs"][::-1]
    music = [library.opening(s) for s in songs]
    ear = Ear(app.stage)
    try:
        chain = ear.self_test(app.stage)
        full = sound_ready(app, album)
        got = {"uncached_ms": [], "cached_ms": [], "wrong_sound_before_ms": [], "uncached_dropouts_ms": [], "cached_dropouts_ms": [], "server_answer_ms": []}
        for name in ("uncached", "cached"):
            for s, x in zip(songs, music):
                if name == "uncached":
                    got["server_answer_ms"].append(ms(library.answer_time()))
                ear.hush()
                t = app.play_row(s["row"])
                time.sleep(3.6)
                found = began(ear, t, x)
                if not found:  # a slow answer of the server is a slow start, not a missing one
                    time.sleep(6.5)
                    found = began(ear, t, x, 10)
                start, lost = found or (None, None)
                got[name + "_ms"].append(ms(start))
                got[name + "_dropouts_ms"].append(lost)
                got["wrong_sound_before_ms"].append(audible(ear.since(t, t + max(start - 0.005, 0))[0]) if start is not None else None)
                app.toggle()
        return got, {"measuring_chain_ms": chain, "full_volume": full}
    finally:
        ear.close()


def seek(app, o):
    """A click into the bar while the song plays, to the first sample from the new place."""
    album = library.album()
    s = max(album["songs"], key=lambda s: s["duration"])
    song = library.whole(s)
    ear = Ear(app.stage)
    try:
        full = sound_ready(app, album)
        if ear.first_sound(app.play_row(s["row"])) is None:
            raise RuntimeError("the song never started")
        time.sleep(1.5)
        x0, x1, y = app.seek_bar()
        time.sleep(3)
        got, off, holes, silent = {}, [], [], []
        for name in ("first_time_there_ms", "again_ms"):
            for to in (0.5, 0.2, 0.8, 0.35, 0.65):
                t = app.click(x0 + (x1 - x0) * to, y)
                time.sleep(4)
                found = heard_from(ear, t, song, to * len(song) / RATE)
                holes.append(found and found[2])
                got.setdefault(name, []).append(found and ms(found[0]))
                off.append(found and round(found[1] - to * len(song) / RATE, 2))
                silent.append(audible(ear.since(time.monotonic() - 2)[0]) == 0)
                if silent[-1]:  # the next seek must start from a playing song again, or it measures something else
                    ear.first_sound(app.play_row(s["row"]))
                    time.sleep(1.5)
        app.toggle()
        return got, {"landed_off_by_s": off, "holes_in_the_sound_ms": holes, "fell_silent": silent, "bar": [round(x0), round(x1)], "full_volume": full}
    finally:
        ear.close()


def size(app, o):
    du = lambda p: int(subprocess.check_output(["du", "-sk", "--apparent-size", str(p)]).split()[0]) / 1024
    got = {"installed_mb": [round(sum(du(p) for p in app.paths), 1)]}
    note = {"files": sum(1 for p in app.paths for f in ([p] if p.is_file() else p.rglob("*")) if f.is_file())}
    image = TOOLS / "feishin/Feishin-linux-x86_64.AppImage"
    if app.name == "feishin" and image.exists():
        note["download_mb"] = round(du(image), 1)
    return got, note


RUN = {"cold": lambda a, o: start(a, o, True), "warm": lambda a, o: start(a, o, False), "memory": memory, "cpu": cpu, "scroll": scroll,
       "pages": pages, "search": search, "click": click, "seek": seek, "size": size}
RUNS = {"cold": 5, "warm": 5, "memory": 1, "pages": 5}
TIMES = {"memory": 3, "scroll": 3, "click": 4, "seek": 2}  # how often `all` repeats a scenario from a fresh start


def busy():
    """CPU seconds the whole machine has worked, and the seconds it had."""
    v = [int(x) for x in open("/proc/stat").readline().split()[1:9]]
    return (sum(v) - v[3] - v[4]) / 100, sum(v) / 100


def one(name, scenario, o):
    """Runs one scenario for one app on a stage of its own and prints what came out, failures included."""
    o.runs = o.want_runs or RUNS.get(scenario, 1)
    b = busy()
    time.sleep(2)  # nothing of ours runs in this time, so what is busy here is somebody else
    b0, t0, out = busy(), time.monotonic(), {"app": name, "scenario": scenario}
    others = round(100 * (b0[0] - b[0]) / (b0[1] - b[1]), 1)
    try:
        with Stage() as stage:
            app = APPS[name](stage, True) if name == "feishin" and o.input == "real" else APPS[name](stage)
            raw, note = RUN[scenario](app, o)
            # The app's own work and the picture taking aren't background noise, but are all that is meant to run.
        out |= {"samples": raw, "summary": {k: spread(v) for k, v in raw.items()}, "notes": note}
    except Exception as e:  # a scenario that fails is a result to report
        out["failed"] = f"{type(e).__name__}: {e}"[:300]
    b1 = busy()
    out |= {"input": "debugging port" if name == "feishin" and o.input == "cdp" else "real events", "took_s": round(time.monotonic() - t0, 1),
            "machine_busy_percent": round(100 * (b1[0] - b0[0]) / (b1[1] - b0[1]), 1), "others_busy_percent": others, "load_at_start": round(o.load, 1), "rehearsal_under_load": o.load > 1.5 or others > 15}
    print(json.dumps(out), flush=True)
    return out


def machine():
    cpu_name = next((x.split(":", 1)[1].strip() for x in open("/proc/cpuinfo") if x.startswith("model name")), "")
    ac = [p.read_text().strip() for p in pathlib.Path("/sys/class/power_supply").glob("A*/online")]
    return {"cpu": cpu_name, "threads": os.cpu_count(), "kernel": platform.release(), "on_mains": "1" in ac, "window": list(SCREEN),
            "governor": pathlib.Path("/sys/devices/system/cpu/cpu0/cpufreq/scaling_governor").read_text().strip(), "date": time.strftime("%Y-%m-%d %H:%M")}


def report(path):
    rows = {}
    for line in path.read_text().splitlines():
        r = json.loads(line)
        if "machine" in r:
            print(f"{path.name}, {r['machine']['cpu']}, {r['machine']['date']}")
        if "failed" in r:
            print(f"FAILED {r['app']} {r['scenario']}: {r['failed']}")
        if r.get("rehearsal_under_load") and r["load_at_start"] > 1.5 and "warned" not in rows:
            rows["warned"] = print("REHEARSAL UNDER LOAD: these numbers prove the scripts, not the apps.")
        if "samples" in r:
            for k, v in r["samples"].items():
                rows.setdefault((r["scenario"], k), {}).setdefault(r["app"], []).extend(v)
    rows.pop("warned", None)
    for r in map(json.loads, path.read_text().splitlines()):
        if r.get("rehearsal_under_load") and r["load_at_start"] <= 1.5:
            print(f"DISTURBED {r['app']} {r['scenario']}: other programs used {r['others_busy_percent']} % of the machine; run it again")
    for (scenario, k), v in rows.items():
        for a, x in v.items():
            s = spread(x)
            if k == "first_content_ms" and s["n"] and s["max"] - s["min"] > 0.2 * s["median"]:
                print(f"UNEVEN {a} {scenario}: first content came after {s['min']:g} to {s['max']:g} ms; repeat {scenario}")
    print("\n| Scenario | Number | Feishin | Crinkle | Times better |\n| --- | --- | ---: | ---: | ---: |")
    for (scenario, k), v in rows.items():
        s = {a: spread(x) for a, x in v.items()}
        cell = lambda a: "" if a not in s else "no sample" if not s[a]["n"] else f"{s[a]['median']:g} ({s[a]['p25']:g} to {s[a]['p75']:g}, n {s[a]['n']}" + (f", {s[a]['missing']} missing)" if s[a]["missing"] else ")")
        f, c = (s.get(a, {}).get("median") for a in ("feishin", "crinkle"))
        better = f"{f / c:.{1 if f > c else 2}f}" if f and c and k != "server_answer_ms" else ""
        if better and scenario == "click" and min(f, c) < 10:
            better = "under 10 ms"  # a sound may be dated 5 ms too early, so a ratio would mean nothing
        print(f"| {scenario} | {k} | {cell('feishin')} | {cell('crinkle')} | {better} |")


def stopped(*_):
    """Leaves in the ordinary way, so the stage is taken down. A second signal, which `timeout` sends, must not cut that short."""
    for sig in (signal.SIGTERM, signal.SIGINT):
        signal.signal(sig, signal.SIG_IGN)
    raise SystemExit("stopped")


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("what", choices=[*SCENARIOS, "all", "prepare", "report"])
    a.add_argument("file", nargs="?", type=pathlib.Path)
    a.add_argument("--app", choices=[*APPS, "both"], default="both")
    a.add_argument("--runs", dest="want_runs", type=int, help="starts, laps or tours per scenario")
    a.add_argument("--secs", type=float, default=35, help="longest scroll")
    a.add_argument("--input", choices=["cdp", "real"], default="cdp", help="how Feishin is driven")
    a.add_argument("--pictures", type=pathlib.Path, help="folder for small gray pictures of the start; they show the library, so keep them out of the project")
    a.add_argument("--once", action="store_true", help="`all` without repeating scenarios, for a rehearsal")
    a.add_argument("--anyway", action="store_true", help="run `all` although the machine is busy")
    o = a.parse_args()
    if o.what != "report" and not (library.SERVER and library.USER and library.PASSWORD):
        raise SystemExit("set BENCH_SERVER, BENCH_USER and BENCH_PASSWORD to a Navidrome server and an account on it")
    if o.what == "report":
        return report(o.file or max((HERE / "results").glob("*.jsonl"), key=lambda p: p.stat().st_mtime))
    if "crinklebench" not in open("/proc/self/cgroup").read():
        # A scope of our own, so the app can get a control group: exact CPU time, and nothing survives.
        unit = f"--unit=crinklebench-{os.getpid()}"
        os.execvp("systemd-run", ["systemd-run", "--user", "--scope", "--quiet", "--collect", "-p", "Delegate=yes",
                                  "-p", f"RuntimeMaxSec={7200 if o.what == 'all' else 600}", unit, sys.executable, *sys.argv])
    for sig in (signal.SIGTERM, signal.SIGINT):
        signal.signal(sig, stopped)
    (TOOLS / "bench").mkdir(exist_ok=True)
    alone = open(TOOLS / "bench/lock", "w")
    try:
        fcntl.flock(alone, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        raise SystemExit("another bench is running, and both would use the same profiles")
    names = list(APPS) if o.app == "both" else [o.app]
    o.load = os.getloadavg()[0]
    if o.what == "prepare":
        for n in names:
            with Stage() as stage:
                print(json.dumps({"app": n, "prepared": True, "full_volume": APPS[n](stage).prepare()}), flush=True)
        return
    if o.what != "all":
        for n in names:
            one(n, o.what, o)
        return
    end = time.monotonic() + 1200  # a build that ran just before takes minutes to leave the average
    while o.load > 1.5 and not o.anyway:
        if time.monotonic() > end:
            raise SystemExit(f"load is still {o.load:.1f}; make the machine idle, or say --anyway")
        print(f"load is {o.load:.1f}, waiting for 1.5", file=sys.stderr, flush=True)
        time.sleep(30)
        o.load = os.getloadavg()[0]
    (HERE / "results").mkdir(exist_ok=True)
    path = HERE / "results" / time.strftime(("rehearsal-" if o.load > 1.5 or o.once else "") + "%Y-%m-%d-%H%M.jsonl")
    with open(path, "w") as f:
        f.write(json.dumps({"machine": machine()}) + "\n")
        for scenario in SCENARIOS:
            for _ in range(1 if o.once else TIMES.get(scenario, 1)):
                for n in names:  # turn by turn, so a slow minute of the network hits both
                    f.write(json.dumps(one(n, scenario, o)) + "\n")
                    f.flush()
    print(f"\n{path}\n")
    report(path)


if __name__ == "__main__":
    main()
