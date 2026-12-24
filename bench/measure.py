# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy"]
# ///
"""Measures a desktop app from the outside, the same way for every app.

  uv run bench/measure.py start --runs 5 -- CMD...     launch to first content, and to a settled window
  uv run bench/measure.py rest  --settle 15 --secs 20 -- CMD...   memory (PSS) and CPU of the whole process tree
  uv run bench/measure.py size PATH...

The screen is filmed at 60 fps, so times are good to about one frame. PSS shares common pages out fairly:
summing RSS would count them once per process and flatter whoever has fewer processes.
"""
import argparse, json, os, signal, statistics, subprocess, sys, time
import numpy as np

W, H, FPS = 160, 100, 60
DISPLAY = os.environ.get("BENCH_DISPLAY", ":201")
TICK = os.sysconf("SC_CLK_TCK")


def tree(root):
    kids = {}
    for p in filter(str.isdigit, os.listdir("/proc")):
        try:
            f = open(f"/proc/{p}/stat").read().rsplit(")", 1)[1].split()
            kids.setdefault(int(f[1]), []).append(int(p))
        except OSError:
            pass
    out, todo = [], [root]
    while todo:
        p = todo.pop()
        out.append(p)
        todo += kids.get(p, [])
    return out


def launch(cmd):
    env = {k: v for k, v in os.environ.items() if k != "WAYLAND_DISPLAY"} | {"DISPLAY": DISPLAY}
    return subprocess.Popen(cmd, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)


def stop(p):
    pids = tree(p.pid)
    for sig, wait in ((signal.SIGTERM, 1.5), (signal.SIGKILL, 0.5)):
        for q in pids:
            try:
                os.kill(q, sig)
            except ProcessLookupError:
                pass
        time.sleep(wait)
    p.wait()


def start_once(cmd, secs):
    cam = subprocess.Popen(
        ["ffmpeg", "-v", "quiet", "-f", "x11grab", "-framerate", str(FPS), "-video_size", "1280x800", "-i", DISPLAY,
         "-vf", f"scale={W}:{H}:flags=area,format=gray", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    frames, times, app, t0 = [], [], None, 0.0
    while True:
        b = cam.stdout.read(W * H)
        now = time.monotonic()
        if len(b) < W * H:
            break
        frames.append(np.frombuffer(b, np.uint8).astype(np.int16))
        times.append(now)
        if app is None and len(frames) == 30:
            t0, app = time.monotonic(), launch(cmd)
        if app and now - t0 > secs:
            break
    cam.stdout.close()
    cam.kill()
    cam.wait()
    stop(app)
    base = frames[25]
    after = [(t - t0, f) for t, f in zip(times, frames) if t > t0]
    # First content: more than 2 % of the screen shows something that isn't the empty screen or one flat colour.
    first = next((t for t, f in after if (np.abs(f - base) > 12).mean() > 0.02 and f.std() > 4), None)
    end = after[-1][1]
    settled = 0.0
    for t, f in after:
        if (np.abs(f - end) > 12).mean() > 0.02:
            settled = t
    return first, settled


def cpu(pids):
    n = 0
    for p in pids:
        try:
            f = open(f"/proc/{p}/stat").read().rsplit(")", 1)[1].split()
            n += int(f[11]) + int(f[12])
        except OSError:
            pass
    return n / TICK


def pss(pids):
    n = 0
    for p in pids:
        try:
            n += next(int(l.split()[1]) for l in open(f"/proc/{p}/smaps_rollup") if l.startswith("Pss:"))
        except (OSError, StopIteration):
            pass
    return n / 1024


def main():
    a = argparse.ArgumentParser()
    a.add_argument("what", choices=["start", "rest", "size"])
    a.add_argument("--runs", type=int, default=5)
    a.add_argument("--window", type=float, default=8)
    a.add_argument("--settle", type=float, default=15)
    a.add_argument("--secs", type=float, default=20)
    a.add_argument("paths", nargs="*")
    argv = sys.argv[1:]
    cut = argv.index("--") if "--" in argv else len(argv)
    o = a.parse_args(argv[:cut])
    cmd = argv[cut + 1:] or o.paths
    out = {"what": o.what, "load": os.getloadavg()[0]}
    if o.what == "size":
        out["mb"] = sum(int(subprocess.check_output(["du", "-sk", p]).split()[0]) for p in cmd) / 1024
    elif o.what == "start":
        got = [start_once(cmd, o.window) for _ in range(o.runs)]
        out["first_ms"] = [f and round(f * 1000) for f, _ in got]
        out["settled_ms"] = [round(s * 1000) for _, s in got]
        out["first_median"] = statistics.median([x for x in out["first_ms"] if x] or [0])
        out["settled_median"] = statistics.median(out["settled_ms"])
    else:
        p = launch(cmd)
        time.sleep(o.settle)
        c0, t0 = cpu(tree(p.pid)), time.monotonic()
        time.sleep(o.secs)
        pids = tree(p.pid)
        out |= {"cpu_percent": round(100 * (cpu(pids) - c0) / (time.monotonic() - t0), 2), "pss_mb": round(pss(pids), 1), "processes": len(pids)}
        stop(p)
    print(json.dumps(out))


main()
