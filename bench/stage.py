"""A place to run one app where nothing can disturb the user or the numbers: a screen, a sound server that ends in a
null sink, a message bus and a control group of its own. Everything goes away when the stage closes."""
import os
import pathlib
import shutil
import signal
import socket
import struct
import subprocess
import tempfile
import threading
import time

HERE = pathlib.Path(__file__).resolve().parent
SCREEN = (1280, 800)
QUIET = {"stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL, "stdin": subprocess.DEVNULL}


def wait_for(what, test, secs=10.0, step=0.05):
    end = time.monotonic() + secs
    while time.monotonic() < end:
        if (got := test()):
            return got
        time.sleep(step)
    raise RuntimeError(f"gave up waiting for {what} after {secs:.0f} s")


class Viewer(threading.Thread):
    """A viewer that never asks for a picture. Xvnc paces its frame clock down to 1 Hz while nobody is connected."""

    def __init__(self, path):
        super().__init__(daemon=True)
        self.s = socket.socket(socket.AF_UNIX)
        self.s.connect(str(path))
        r = lambda n: self.s.recv(n, socket.MSG_WAITALL)
        r(12)
        self.s.sendall(b"RFB 003.008\n")
        r(r(1)[0])
        self.s.sendall(b"\x01")
        r(4)
        self.s.sendall(b"\x01")
        r(20)
        r(struct.unpack(">I", r(4))[0])

    def run(self):
        try:
            while self.s.recv(65536):
                pass
        except OSError:
            pass


class Stage:
    def __init__(self):
        self.dir = pathlib.Path(tempfile.mkdtemp(prefix="crinklebench-", dir=os.environ["XDG_RUNTIME_DIR"]))
        self.procs, self.app = [], None
        try:
            self._open()
        except BaseException:
            self.close()
            raise

    def _run(self, *cmd, env=None, log=None):
        out = open(self.dir / f"{log or cmd[0]}.log", "wb")
        p = subprocess.Popen(cmd, env=env, stdin=subprocess.DEVNULL, stdout=out, stderr=out, start_new_session=True)
        self.procs.append(p)
        return p

    def _open(self):
        d = self.dir
        # `CRINKLE_OUTPUT=null` would silence what is to be heard here, and `CRINKLE_TRACE` would cost time.
        base = {k: v for k, v in os.environ.items()
                if k not in ("WAYLAND_DISPLAY", "PULSE_SERVER", "PULSE_SINK", "PIPEWIRE_REMOTE", "PIPEWIRE_NODE", "XAUTHORITY")
                and not k.startswith(("CLAUDE", "ANTHROPIC", "CRINKLE_", "VIRTUAL_ENV"))}
        for n in (i for i in range(210, 240) if not os.path.exists(f"/tmp/.X11-unix/X{i}")):
            self.display = f":{n}"
            self.xvnc = self._run("Xvnc", self.display, "-geometry", "%dx%d" % SCREEN, "-depth", "24", "-rfbport", "-1",
                                  "-rfbunixpath", str(d / "rfb"), "-SecurityTypes", "None", "-rendernode", "/dev/dri/renderD128", env=base)
            wait_for("the screen", lambda: (d / "rfb").exists() or self.xvnc.poll() is not None, 30)
            if self.xvnc.poll() is None:
                break  # or else somebody took the number between the look and the start
        else:
            raise RuntimeError("no X screen would start")
        # The runtime folder too is ours: the user's holds the sockets of their desktop and their sound server.
        self.env = base | {"DISPLAY": self.display, "XDG_RUNTIME_DIR": str(d), "PIPEWIRE_RUNTIME_DIR": str(d), "PULSE_RUNTIME_PATH": str(d / "pulse"),
                           "PULSE_SERVER": f"unix:{d}/pulse/native", "DBUS_SESSION_BUS_ADDRESS": f"unix:path={d}/bus",
                           "XDG_SESSION_TYPE": "x11", "GDK_BACKEND": "x11"}
        (d / "pulse").mkdir()
        bus = shutil.which("dbus-daemon")
        if not bus:
            raise RuntimeError("dbus-daemon is missing")
        self._run(bus, "--config-file", str(HERE / "conf/bus.xml"), "--nofork", "--nopidfile", f"--address=unix:path={d}/bus", env=self.env, log="bus")
        wait_for("the message bus", (d / "bus").exists)
        # The server's own folders: a user's PipeWire drop-ins would otherwise bring real devices back.
        own = self.env | {"XDG_CONFIG_HOME": str(d / "cfg"), "XDG_STATE_HOME": str(d / "state")}
        self.sound = self._run("pipewire", "-c", str(HERE / "conf/pipewire.conf"), env=own)
        wait_for("the sound server", (d / "pipewire-0").exists)
        self._run("wireplumber", "-p", "policy", env=own)
        self._run("pipewire-pulse", env=own)
        wait_for("the sound server's Pulse side", (d / "pulse/native").exists)
        self.viewer = Viewer(d / "rfb")
        self.viewer.start()
        self._run("openbox", "--config-file", str(HERE / "conf/openbox.xml"), env=self.env)
        sinks = wait_for("the null sink", lambda: self.pactl("list", "short", "sinks").strip())
        if len(sinks.splitlines()) != 1 or "\tbench\t" not in sinks:
            raise RuntimeError(f"expected only the null sink, found: {sinks}")
        wait_for("the null sink to be the default", lambda: self.pactl("get-default-sink").strip() == "bench")
        own_group = pathlib.Path("/sys/fs/cgroup" + open("/proc/self/cgroup").read().split("::")[1].strip())
        self.group = own_group / f"app-{os.getpid()}"
        self.group.mkdir(exist_ok=True)
        time.sleep(0.5)

    def pactl(self, *a):
        return subprocess.run(["pactl", *a], env=self.env, capture_output=True, text=True).stdout

    def launch(self, cmd, env):
        """Starts the app in its own control group. Returns the moment just before the process was made."""
        procs = str(self.group / "cgroup.procs")

        def join():
            with open(procs, "w") as f:
                f.write("0")

        t = time.monotonic()
        self.app = subprocess.Popen(cmd, env=self.env | env, preexec_fn=join, start_new_session=True, **QUIET)
        return t

    def pids(self):
        return [int(x) for x in (self.group / "cgroup.procs").read_text().split()]

    def cpu(self):
        """CPU seconds the app and every process it ever had have used, to the microsecond."""
        return int((self.group / "cpu.stat").read_text().split()[1]) / 1e6

    def memory(self):
        """PSS in MB of the whole app, swapped out pages included, and what it has from the GPU driver beyond that:
        what was allocated, because the resident part drops to nothing when a full machine moves it out."""
        n, gpu = 0, {}
        for p in self.pids():
            try:
                n += sum(int(x.split()[1]) for x in open(f"/proc/{p}/smaps_rollup") if x.startswith(("Pss:", "SwapPss:")))
                fds = os.listdir(f"/proc/{p}/fdinfo")
            except OSError:
                continue  # it ended meanwhile
            for fd in fds:
                try:
                    got = dict(x.split(":", 1) for x in open(f"/proc/{p}/fdinfo/{fd}").read().splitlines() if x.startswith("drm-"))
                except OSError:
                    continue  # a file closed meanwhile must not cost the ones after it
                if "drm-client-id" in got:
                    gpu[got.get("drm-pdev"), got["drm-client-id"]] = sum(int(v.split()[0]) for k, v in got.items() if k.startswith("drm-total-"))
        return {"pss_mb": round(n / 1024, 1), "gpu_mb": round(sum(gpu.values()) / 1024, 1), "processes": len(self.pids())}

    def stop_app(self):
        """Asks politely, then ends the whole group, helpers that left the process tree included."""
        if not self.app:
            return
        try:
            self.app.send_signal(signal.SIGTERM)
        except ProcessLookupError:
            pass
        end = time.monotonic() + 3
        while self.pids() and time.monotonic() < end:
            self.app.poll()
            time.sleep(0.05)
        if self.pids():
            (self.group / "cgroup.kill").write_text("1")
        self.app.wait()
        self.app = None
        time.sleep(0.5)

    def close(self):
        if getattr(self, "group", None):
            self.stop_app()
            for _ in range(20):
                try:
                    self.group.rmdir()
                    break
                except OSError:
                    time.sleep(0.1)
        for p in reversed(self.procs):
            p.terminate()
        for p in self.procs:
            try:
                p.wait(3)
            except subprocess.TimeoutExpired:
                p.kill()
                p.wait()
        shutil.rmtree(self.dir, ignore_errors=True)

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()
