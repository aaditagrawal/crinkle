"""The two apps behind one set of verbs. Every verb that is timed returns the moment its key or button went down."""
import json
import os
import pathlib
import shutil
import subprocess
import time
import urllib.request

import library
from stage import wait_for
from x11 import Eye, Hands

TOOLS = pathlib.Path(os.path.expanduser("~/.local/share/chillifries-toolchain"))
PAGES = ("albums", "artists", "songs", "home")


class App:
    """Folders are kept apart from the ones people use: `template` is the state after signing in, `profile` is what runs."""

    def __init__(self, stage):
        self.stage, self.paths = stage, self.files()
        self.home = TOOLS / "bench" / self.name
        self.profile, self.template = self.home / "profile", self.home / "template"
        self.hands = Hands(stage.display)

    def reset(self):
        """The same signed-in state before every scenario."""
        shutil.rmtree(self.profile, ignore_errors=True)
        shutil.copytree(self.template, self.profile, symlinks=True)

    def env(self):
        p = self.profile
        for d in ("config", "cache", "data", "state"):
            (p / d).mkdir(parents=True, exist_ok=True)
        return {"XDG_CONFIG_HOME": f"{p}/config", "XDG_CACHE_HOME": f"{p}/cache", "XDG_DATA_HOME": f"{p}/data", "XDG_STATE_HOME": f"{p}/state"}

    def start(self):
        return self.stage.launch(self.cmd, self.env())

    def settle(self, still=1.5, patience=25):
        """Waits until the window shows something and has stopped changing."""
        eye, end = Eye(self.stage.display, step=8), time.monotonic() + patience
        last, since = eye.look(), time.monotonic()
        while time.monotonic() < end:
            time.sleep(0.05)
            now = eye.look()
            if (abs(now.astype(int) - last) > 12).mean() > 0.01:
                last, since = now, time.monotonic()
            elif time.monotonic() - since > still and now.std() > 4:
                break
        eye.close()

    def picture(self, name):
        """What the screen shows, for a person to check. It shows the library, so it stays with the profiles."""
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "x11grab", "-video_size", "1280x800", "-i", self.stage.display,
                        "-frames:v", "1", str(self.home / f"{name}.png")], check=False)

    def wheel_at(self, x, y):
        self.hands.move(x, y)
        time.sleep(0.1)

    def notch(self, down=True):
        self.hands.wheel(down)

    board = None  # where the app draws to the music on its home page, if it does

    def board_moves(self, secs=1.0):
        """New pictures a second of what is drawn to the music."""
        if not self.board:
            return 0
        eye, n, end = Eye(self.stage.display, self.board, 2), 0, time.monotonic() + secs
        last = eye.look()
        while time.monotonic() < end:
            now = eye.look()
            if (now != last).any():
                last, n = now, n + 1
            time.sleep(0.003)
        eye.close()
        return round(n / secs)

    def fold_visualiser(self):
        """Puts away what the app draws to the music on its home page; False if it draws nothing there."""
        return False

    def points_per_notch(self):
        """How far one wheel notch moves the song list, which must be at its top. Read off the screen."""
        eye = Eye(self.stage.display, self.rows, 1)
        before = eye.look().astype(int)
        for _ in range(2):
            self.notch()
        time.sleep(1.2)
        after = eye.look().astype(int)
        eye.close()
        h = len(before)
        off = [abs(before[d:] - after[:h - d]).mean() for d in range(h - 60)]
        d = min(range(len(off)), key=off.__getitem__)
        if not d:
            raise RuntimeError("the wheel doesn't move the song list")
        return d / 2

    def roll(self, points, speed, notch, go_on=lambda: True):
        """Turns the wheel so that the page moves `speed` points a second."""
        t0, sent = time.monotonic(), 0
        while sent * notch < points and go_on():
            while sent * notch < min((time.monotonic() - t0) * speed, points):
                self.notch()
                sent += 1
            time.sleep(0.002)

    def key(self, name, *mods):
        return self.hands.key(name, *mods)

    def click(self, x, y, times=1):
        return self.hands.click(x, y, times)


class Feishin(App):
    name = "feishin"
    restores_queue = False
    root = pathlib.Path(os.environ.get("BENCH_FEISHIN", TOOLS / "feishin/squashfs-root"))
    cmd = [str(root / "feishin"), "--no-sandbox", "--remote-debugging-port=9333"]
    centre = (400, 140, 1270, 710)
    rows = (720, 200, 900, 640)
    results = (344, 107, 936, 755)
    bar = (532, 748, 777)
    routes = {"home": "#/", "albums": "#/library/albums", "artists": "#/library/album-artists", "songs": "#/library/songs"}

    def __init__(self, stage, real_input=False):
        super().__init__(stage)
        self.real, self.ws, self.n = real_input, None, 0

    def start(self):
        self.ws = None
        return super().start()

    def env(self):
        return super().env() | {"ELECTRON_DISABLE_SANDBOX": "1"}

    def files(self):
        return [self.root]

    # The debugging port.

    def port(self):
        from websockets.sync.client import connect
        if self.ws:
            return
        def page():
            try:
                with urllib.request.urlopen("http://127.0.0.1:9333/json", timeout=2) as f:
                    return next((t for t in json.load(f) if t["type"] == "page"), None)
            except OSError:
                return None
        self.ws = connect(wait_for("Feishin's debugging port", page, 30)["webSocketDebuggerUrl"], max_size=None, max_queue=None, ping_interval=None, compression=None)

    def send(self, method, **params):
        self.n += 1
        self.ws.send(json.dumps({"id": self.n, "method": method, "params": params}))
        return self.n

    def call(self, method, **params):
        n = self.send(method, **params)
        while (m := json.loads(self.ws.recv(timeout=20))).get("id") != n:
            pass
        if "error" in m:
            raise RuntimeError(f"{method}: {m['error']}")
        return m["result"]

    def js(self, text):
        got = self.call("Runtime.evaluate", expression=text, awaitPromise=True, returnByValue=True)
        if "exceptionDetails" in got:
            raise RuntimeError("the page refused: " + got["exceptionDetails"].get("text", ""))
        return got["result"].get("value")

    def click(self, x, y, times=1):
        if self.real:
            return super().click(x, y, times)
        at = {"x": x, "y": y}
        self.call("Input.dispatchMouseEvent", type="mouseMoved", **at)
        time.sleep(0.12)
        for i in range(times):
            t = time.monotonic()
            self.send("Input.dispatchMouseEvent", type="mousePressed", button="left", buttons=1, clickCount=i + 1, **at)
            self.send("Input.dispatchMouseEvent", type="mouseReleased", button="left", clickCount=i + 1, **at)
            if i + 1 < times:
                time.sleep(0.06)
        return t

    def wheel_at(self, x, y):
        self.spot = {"x": x, "y": y}
        super().wheel_at(x, y)

    def notch(self, down=True):
        if self.real:
            return super().notch(down)
        self.send("Input.dispatchMouseEvent", type="mouseWheel", deltaX=0, deltaY=120 if down else -120, **self.spot)

    def key(self, name, *mods):
        if self.real:
            return super().key(name, *mods)
        special = {"Escape": 27, "space": 32}
        k = {"windowsVirtualKeyCode": special.get(name, ord(name[0].upper())), "key": " " if name == "space" else name,
             "code": f"Key{name.upper()}" if len(name) == 1 else name.capitalize(), "modifiers": 2 if "Control_L" in mods else 0}
        text = {} if mods or name == "Escape" else {"text": k["key"]}
        t = time.monotonic()
        self.send("Input.dispatchKeyEvent", type="keyDown" if text else "rawKeyDown", **k, **text)
        self.send("Input.dispatchKeyEvent", type="keyUp", **k)
        return t

    # The verbs.

    def ready(self):
        self.port()
        wait_for("Feishin's window", lambda: self.js("document.querySelectorAll('a[href=\"#/library/albums\"]').length"), 30)
        self.settle()
        if self.js("!!document.querySelector('input[type=password]')"):
            raise RuntimeError("Feishin is signed out; run its signin.ts again and then `prepare`")

    def _box(self, pick):
        """The middle of an element, after bringing it into view."""
        got = self.js(f"(()=>{{const e={pick};if(!e)return null;const f=()=>{{const b=e.getBoundingClientRect();return [b.x+b.width/2,b.y+b.height/2]}};"
                      "let p=f();if(p[1]>690||p[1]<150&&p[0]>400){e.scrollIntoView({block:'center'});p=f()}return p})()")
        if not got:
            raise RuntimeError(f"Feishin shows nothing for {pick}")
        return got

    def tab(self, page):
        return self.click(*self._box(f"document.querySelector('a[href=\"{self.routes[page]}\"]')"))

    def open_album(self, album):
        self.js(f"location.hash='#/library/albums/{album['id']}'")
        wait_for("the album", lambda: self.js("document.querySelectorAll('[data-row-index$=\"-1\"]').length"), 15)
        self.settle(1.0)

    def play_row(self, row):
        x, y = self._box(f"[...document.querySelectorAll('[data-row-index$=\"-{row + 1}\"]')][1]")
        time.sleep(0.2)
        return self.click(x, y, 2)

    def toggle(self):
        return self.click(640, 742)

    def seek_bar(self):
        return self.bar

    def full_volume(self):
        self.click(1263, 759)
        time.sleep(0.4)
        return self.js("Math.max(...[...document.querySelectorAll('[role=slider]')].map(e=>e.getBoundingClientRect().x>1100?+e.ariaValueNow:0))") >= 99

    def open_search(self):
        self.key("k", "Control_L")
        wait_for("the search box", lambda: self.js("document.activeElement?.tagName==='INPUT'"), 5)

    def close_search(self):
        self.key("Escape")

    def song_page_top(self):
        self.tab("songs")
        wait_for("the song list", lambda: (self.js(self.LIST + "?.scrollHeight") or 0) > 100_000, 20)
        self.settle(1.0)
        self.wheel_at(1000, 450)

    LIST = "[...document.querySelectorAll('div')].find(e=>e.scrollHeight>e.clientHeight+3000&&e.getBoundingClientRect().x>650&&getComputedStyle(e).overflowY==='scroll')"

    def scrolled(self):
        """How much of the list has gone by, 0 to 1."""
        return round(self.js(f"(e=>e?e.scrollTop/(e.scrollHeight-e.clientHeight):0)({self.LIST})"), 3)

    def prepare(self):
        """Takes the signed-in profile and changes three things: one endless song list instead of 33 pages, because the
        other app has one and a page of 100 can't be scrolled through; no question before a queue is replaced, because
        the time to answer it would count as time to sound; and full volume."""
        shutil.rmtree(self.home, ignore_errors=True)
        self.home.mkdir(parents=True)
        shutil.copytree(TOOLS / "feishin/profile", self.profile, symlinks=True)
        self.start()
        self.ready()
        self.tab("songs")
        self.settle(1.0)
        self.click(1258, 117)
        pick = "[...document.querySelectorAll('[role=dialog] label, [role=dialog] button')].find(e=>/^infinite$/i.test(e.textContent.trim()))"
        wait_for("the list settings", lambda: self.js(f"!!({pick})"), 5)
        time.sleep(0.4)
        self.click(*self._box(pick))
        time.sleep(0.5)
        self.key("Escape")
        time.sleep(1)
        ok = self.full_volume()
        self.open_album(library.album())
        self.play_row(0)
        time.sleep(4)
        self.toggle()
        ask = "[...document.querySelectorAll('[role=dialog] button')].find(e=>/^confirm$/i.test(e.textContent.trim()))"
        for left in (2, 1, 0):  # when the first song was slow to come there is no queue yet, and nothing to ask about
            self.play_row(1)
            try:
                wait_for("the question about the queue", lambda: self.js(f"!!({ask})"), 5)
                break
            except RuntimeError:
                if not left:
                    raise
        time.sleep(0.4)
        self.click(*self._box("document.querySelector('[role=dialog] input[type=checkbox]')"))
        time.sleep(0.2)
        self.click(*self._box(ask))
        time.sleep(3)
        self.toggle()
        self.play_row(0)
        time.sleep(2)
        if self.js("!!document.querySelector('[role=dialog]')"):
            raise RuntimeError("Feishin still asks before it replaces the queue")
        self.toggle()
        self.song_page_top()
        for p in PAGES:  # fills the picture cache as a second day of use would
            self.tab(p)
            self.settle(1.0)
        self.stage.stop_app()
        shutil.copytree(self.profile, self.template, symlinks=True, ignore=shutil.ignore_patterns("Singleton*"))
        return ok

    def song_cache(self):
        return [p for p in self.profile.glob("config/*/*") if p.name in ("Cache", "Media Cache", "Service Worker")]


class Crinkle(App):
    """Places follow `Grid` in app/theme.blood at 1280 x 800, with the side column there: from the left 8 of air, the rail
    248, 4, the page 648, 4, the column 360, 8; from the top 60 for the tabs, 644 for the tiles, the player."""
    name = "crinkle"
    restores_queue = True
    cmd = [os.environ.get("BENCH_CRINKLE", str(pathlib.Path(__file__).resolve().parent.parent / "build/crinkle-linux/bin/crinkle"))]
    centre = (260, 60, 908, 704)
    rows = (340, 104, 600, 680)
    results = centre
    tabs = {"home": 304, "albums": 390, "artists": 478, "songs": 562}
    board = (930, 330, 1254, 686)  # the visualiser under Up next
    under_hero = 8  # notches that bring an album's first eight songs into view at once

    def files(self):
        """Its tree or folder, or what BENCH_CRINKLE_FILES lists, and every library it brings that no distribution has."""
        if not os.access(self.cmd[0], os.X_OK):
            raise RuntimeError(f"no Crinkle at {self.cmd[0]}; name it with BENCH_CRINKLE")
        given = os.environ.get("BENCH_CRINKLE_FILES")
        here = pathlib.Path(self.cmd[0]).resolve().parent
        if here.name == "bin" and (here.parent / "share").is_dir():
            here = here.parent  # an installed tree: bin and share
        tops = [pathlib.Path(p).resolve() for p in given.split(":")] if given else [here]
        ldd = subprocess.run(["ldd", self.cmd[0]], capture_output=True, text=True).stdout
        libs = {pathlib.Path(w).resolve() for w in ldd.split() if w.startswith("/") and not w.startswith(("/lib", "/usr/"))}
        return tops + sorted(f for f in libs if not any(f.is_relative_to(t) for t in tops))

    def ready(self):
        self.settle()

    def tab(self, page):
        return self.click(self.tabs[page], 30)

    def type(self, text):
        for c in text:
            self.key(c.lower() if c != " " else "space", *(["Shift_L"] if c.isupper() else []))
            time.sleep(0.03)

    def open_album(self, album):
        self.open_search()
        self.type(album["name"])
        time.sleep(1)
        self.key("Return")
        self.settle(1.0)
        self.wheel_at(500, 400)
        for _ in range(self.under_hero):
            self.notch()
        self.settle(0.5)

    def play_row(self, row):
        """The table begins 309 points into the page, and a notch is 24."""
        return self.click(500, 60 + 309 - 24 * self.under_hero + 52 * row + 26)

    def toggle(self):
        self.player("call", "PlayPause")

    def fold_visualiser(self):
        self.key("l")
        return True

    def seek_bar(self):
        """Where the bar begins and ends, from where two clicks bring the playing song: its place has moved before."""
        length = float(self.player("get-property", "Metadata").split('"mpris:length" x ')[1].split()[0])
        at = []
        for x in (700, 840):
            self.click(x, 750)
            time.sleep(1)
            at.append((float(self.player("get-property", "Position").split()[1]) - 1e6) / length)
        if not 0 < at[0] < at[1] < 1:
            raise RuntimeError(f"no seek bar where one is expected: clicks led to {at}")
        width = 140 / (at[1] - at[0])
        return 700 - at[0] * width, 700 + (1 - at[0]) * width, 750

    def player(self, verb, what, *args):
        """Asks the app through MPRIS, the standard way for media keys. For things that aren't timed."""
        name = next((x.split()[0] for x in self.mpris("list", "--no-legend").splitlines() if x.startswith("org.mpris.MediaPlayer2.")), None)
        if not name:
            raise RuntimeError("the app isn't on the message bus")
        return self.mpris(verb, name, "/org/mpris/MediaPlayer2", "org.mpris.MediaPlayer2.Player", what, *args)

    def mpris(self, *args):
        return subprocess.run(["busctl", f"--address={self.stage.env['DBUS_SESSION_BUS_ADDRESS']}", *args], capture_output=True, text=True).stdout.strip()

    def full_volume(self):
        self.player("set-property", "Volume", "d", "1.0")
        return self.player("get-property", "Volume") == "d 1"

    def open_search(self):
        self.key("f", "Control_L")  # unlike the slash key, this one also works while a field has the keyboard
        time.sleep(0.4)  # the caret must be there first: outside the field, letters are commands
        self.close_search()

    def close_search(self):
        """An emptied field brings the page before it back."""
        self.key("a", "Control_L")
        self.key("BackSpace")
        time.sleep(0.2)

    def song_page_top(self):
        self.tab("songs")
        self.settle(1.0)
        self.wheel_at(600, 450)

    def scrolled(self):
        return None

    def prepare(self):
        """Signs in through the window, leaves a song and its album in the player, and visits every page once. Without a
        queue there is no side column and the page is wider, which is only so on the first day."""
        shutil.rmtree(self.home, ignore_errors=True)
        self.home.mkdir(parents=True)
        self.start()
        self.ready()
        self.click(994, 299)  # the first line of the form; the others by Tab
        time.sleep(0.5)
        for i, text in enumerate((library.SERVER, library.USER, library.PASSWORD)):
            if i:
                self.key("Tab")
                time.sleep(0.3)
            for c in text:
                self.key({":": "colon", "/": "slash", ".": "period", "-": "minus", " ": "space"}.get(c, c), *(["Shift_L"] if c.isupper() or c == ":" else []))
                time.sleep(0.02)
        self.key("Return")
        kept = lambda: [f for f in (self.profile / "cache/crinkle").rglob("*") if f.is_file() and f.name != "lock"]
        try:
            wait_for("Crinkle to keep a library, so to be signed in", kept, 40)
        finally:
            self.picture("crinkle-prepared")
        time.sleep(8)
        album = library.album()
        self.open_album(album)
        self.play_row(album["park"])
        time.sleep(4)
        ok = self.full_volume()
        self.toggle()
        for p in PAGES:
            self.tab(p)
            self.settle(1.0)
        self.picture("crinkle-prepared")
        self.stage.stop_app()
        shutil.copytree(self.profile, self.template, symlinks=True)
        return ok

    def song_cache(self):
        return [p for p in (self.profile / "cache").rglob("songs*")]


APPS = {"feishin": Feishin, "crinkle": Crinkle}
