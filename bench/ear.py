"""Listens to the null sink's monitor and says when something was first heard, and which part of a song it was."""
import fcntl
import os
import subprocess
import threading
import time

import numpy as np

RATE = 48000
QUIET = 1e-4  # -80 dBFS


class Ear(threading.Thread):
    def __init__(self, stage):
        super().__init__(daemon=True)
        self.p = subprocess.Popen(["parec", "--raw", "--format=float32le", f"--rate={RATE}", "--channels=1", "--latency-msec=5", "-d", "bench.monitor"],
                                  env=stage.env, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        self.parts, self.marks, self.n, self.lock = [], [], 0, threading.Lock()
        self.start()
        end = time.monotonic() + 5
        while self.n < RATE // 2:
            if time.monotonic() > end:
                raise RuntimeError("the null sink's monitor gives no samples")
            time.sleep(0.05)

    def run(self):
        fd, rest = self.p.stdout.fileno(), b""
        while got := os.read(fd, 1 << 16):
            now = time.monotonic()
            got = rest + got
            cut = len(got) // 4 * 4
            got, rest = got[:cut], got[cut:]
            with self.lock:
                self.parts.append(np.frombuffer(got, np.float32))
                self.n += cut // 4
                self.marks.append((now, self.n))

    def _base(self, t):
        """The clock time of sample 0, judged from the least delayed deliveries within 2 s of `t`."""
        near = [m - n / RATE for m, n in self.marks if abs(m - t) < 2] or [self.marks[-1][0] - self.marks[-1][1] / RATE]
        return min(near)

    def since(self, t, until=None):
        """The samples heard from `t` on, and the exact time of the first one."""
        with self.lock:
            base = self._base(t)
            i = max(int((t - base) * RATE), 0)
            j = self.n if until is None else min(int((until - base) * RATE), self.n)
            out, at = [], self.n
            for part in reversed(self.parts):
                at -= len(part)
                if at < j:
                    out.append(part[max(i - at, 0):j - at])
                if at <= i:
                    break
        return (np.concatenate(out[::-1]) if out else np.zeros(0, np.float32)), base + i / RATE

    def first_sound(self, t, patience=10.0):
        """Seconds from `t` to the first audible sample, or None."""
        while time.monotonic() < t + patience:
            x, at = self.since(t)
            loud = np.flatnonzero(np.abs(x) > QUIET)
            if len(loud):
                return at + loud[0] / RATE - t
            time.sleep(0.05)
        return None

    def hush(self, secs=0.4, patience=8.0):
        """Waits until nothing was heard for `secs`."""
        end = time.monotonic() + patience
        while time.monotonic() < end:
            x, _ = self.since(time.monotonic() - secs)
            if len(x) > secs * RATE * 0.7 and np.abs(x).max() <= QUIET:
                return True
            time.sleep(0.05)
        return False

    def close(self):
        self.p.terminate()
        self.p.wait()

    def self_test(self, stage, times=5):
        """Milliseconds from handing a tone to another program until it is heard here: the delay of the measuring chain
        plus that program's own 10 ms. The apps' numbers contain this chain, each to the same amount."""
        p = subprocess.Popen(["pacat", "--raw", "--format=float32le", f"--rate={RATE}", "--channels=1", "--latency-msec=10"], env=stage.env, stdin=subprocess.PIPE)
        fcntl.fcntl(p.stdin.fileno(), 1031, 4096)  # F_SETPIPE_SZ: keep little silence queued ahead of the tone
        calm, tone = np.zeros(240, np.float32).tobytes(), np.full(480, 0.5, np.float32).tobytes()
        got = []
        for _ in range(times):
            end = time.monotonic() + 0.4
            while time.monotonic() < end:
                p.stdin.write(calm)
                p.stdin.flush()
            t = time.monotonic()
            p.stdin.write(tone)
            for _ in range(40):
                p.stdin.write(calm)
            p.stdin.flush()
            got.append(self.first_sound(t, 2))
            self.hush(0.1)
        p.kill()
        p.wait()
        return [g and round(g * 1000, 1) for g in got]


def _low(x):
    """8 kHz is enough to recognise music and forgives the half sample two resamplers may differ by."""
    n = len(x) // 6 * 6
    return x[:n].reshape(-1, 6).mean(axis=1)


def _scores(piece, hay):
    """How alike `piece` and every place in `hay` are, 0 to 1 whatever the volume."""
    n = len(piece)
    if len(hay) <= n or np.abs(piece).max() < 10 * QUIET:
        return np.zeros(1)
    size = 1 << int(np.ceil(np.log2(len(hay) + n)))
    dot = np.fft.irfft(np.fft.rfft(hay, size) * np.conj(np.fft.rfft(piece, size)), size)[:len(hay) - n]
    power = np.cumsum(np.concatenate([[0], hay.astype(np.float64) ** 2]))
    # A place far quieter than the rest holds rounding errors, not music.
    here = np.maximum(power[n:n + len(dot)] - power[:len(dot)], 1e-6 * power[-1])
    return dot / np.sqrt(here * float(piece.astype(np.float64) @ piece) + 1e-12)


def _match(piece, hay):
    score = _scores(piece, hay)
    k = int(score.argmax())
    return k, float(score[k])


def began(ear, t, song, secs=3.5):
    """Seconds from `t` to the first sample of a song played from its start, and the milliseconds of dropouts after it;
    or None if its opening was not heard.

    Pieces of the first two seconds are looked up in the recording, and each says when the song would have begun. The
    earliest such moment counts at which the opening really follows, judged in blocks of 10 ms: a player that fades
    in changes the loudness from block to block but not the shape within one. A loop that comes round again is later."""
    x, at = ear.since(t, t + secs)
    c, ref, r = _low(x), _low(song), int(RATE / 6)
    ref = ref[int(np.argmax(np.abs(ref) > QUIET)):]
    n, b, starts = r // 5, r // 100, set()
    for j in range(0, 2 * r, r // 10):
        score = _scores(ref[j:j + n], c)
        while (k := int(score.argmax())) >= j and score[k] > 0.9:
            starts.add(k - j)
            score[max(k - n // 4, 0):k + n // 4] = 0
    for k in sorted(starts):
        u, v = (y[:25 * b].reshape(-1, b) for y in (c[k:k + 25 * b], ref)) if k + 25 * b <= len(c) else (None, None)
        if u is None:
            break
        same = (u * v).sum(axis=1) > 0.8 * np.sqrt((u * u).sum(axis=1) * (v * v).sum(axis=1)) + 1e-9
        if same[:10].sum() >= 7 and same.sum() >= 15:
            quiet = lambda y: 10 * int((np.abs(y[:len(y) // b * b].reshape(-1, b)).max(axis=1) <= QUIET).sum())
            heard = k + int(np.argmax(np.abs(c[k:]) > QUIET))  # a player may swallow the first moment of a song
            return at + heard / r - t, max(quiet(c[k:]) - quiet(ref[:len(c) - k]), 0)
    return None


def heard_from(ear, t, song, target, secs=3.5):
    """When a song was first heard after `t`, going by the music itself and not by there being sound: old music may go
    on until the change, or come up once more after it. Returns seconds from `t`, the second of the song it started
    at, and the milliseconds of holes in what followed; or None if the song never came.

    A piece from late in the recording is found in the song near `target`; from there both are followed back. Where
    they part because sound was lost, the piece before the hole is looked up again. This is done at the full rate and
    asks for near identity: songs repeat themselves, and at a lower rate a loop's last round passes for this one."""
    c, at = ear.since(t, t + secs)
    n, b, fine = int(0.3 * RATE), RATE // 100, RATE // 500
    lo, hi = max(int((target - 15) * RATE), 0), int((target + 25) * RATE)

    def same(i, shift, size):
        """Whether `size` samples of the recording ending at `i` are the song's, at any volume."""
        if i < size or i - size + shift < 0:
            return False
        u, v = c[i - size:i], song[i - size + shift:i + shift]
        return len(v) == size and np.abs(u).max() > QUIET and float(u @ v) > 0.95 * np.sqrt(float(u @ u) * float(v @ v))

    end = len(c)
    while end > n:
        k, score = _match(c[end - n:end], song[lo:hi])
        if score > 0.95:
            break
        end -= n // 2
    else:
        return None
    first, shift, holes = end - n, lo + k - (end - n), 0  # index in the song = index in the recording + shift
    while True:
        while (step := next((i for i in range(3) if same(first - i * b, shift, b)), None)) is not None:
            first -= (step + 1) * b
        while same(first, shift, fine):
            first -= fine
        # Over a hole of at most 0.6 s, if what comes before it is the song from just before this place. A hole needs
        # no silence in it: a player that runs dry may fade out and in.
        m, pos = 6 * b, first + shift
        for gap in range(0, int(0.6 * RATE), b):
            i, near = first - gap, max(pos - gap - m - b, 0)
            if i < m or pos < m:
                continue
            k, score = _match(c[i - m:i], song[near:pos + b])
            if score > 0.95:
                break
        else:
            break
        holes += gap
        first, shift = i - m, near + k - (i - m)
    if first < b:
        return None  # already there when the click came, so nothing can be said
    return at + first / RATE - t, (first + shift) / RATE, round(1000 * holes / RATE)


def audible(x):
    """Milliseconds of sound in a recording."""
    n = RATE // 200
    x = x[:len(x) // n * n].reshape(-1, n)
    return 5 * int((np.abs(x).max(axis=1) > QUIET).sum()) if len(x) else 0
