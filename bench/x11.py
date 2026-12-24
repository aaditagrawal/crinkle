"""The X screen from the outside: input, pictures and repaint events. Plain ctypes, so a sample costs microseconds."""
import ctypes as C
import time

import numpy as np

X, Xext, Xtst, Xdmg = (C.CDLL(n) for n in ("libX11.so.6", "libXext.so.6", "libXtst.so.6", "libXdamage.so.1"))
libc = C.CDLL(None, use_errno=True)
P, UL = C.c_void_p, C.c_ulong


def _sig(f, res, *args):
    f.restype, f.argtypes = res, args


class XImage(C.Structure):
    _fields_ = [(n, C.c_int) for n in ("width", "height", "xoffset", "format")] + [("data", P)] + [
        (n, C.c_int) for n in ("byte_order", "unit", "bit_order", "pad", "depth", "bytes_per_line", "bits_per_pixel")
    ] + [(n, UL) for n in ("red", "green", "blue")] + [("obdata", P)] + [(f"f{i}", P) for i in range(6)]


class Shm(C.Structure):
    _fields_ = [("shmseg", UL), ("shmid", C.c_int), ("shmaddr", P), ("readOnly", C.c_int)]


_sig(X.XOpenDisplay, P, C.c_char_p)
_sig(X.XDefaultRootWindow, UL, P)
_sig(X.XDefaultVisual, P, P, C.c_int)
_sig(X.XSync, C.c_int, P, C.c_int)
_sig(X.XFlush, C.c_int, P)
_sig(X.XPending, C.c_int, P)
_sig(X.XNextEvent, C.c_int, P, P)
_sig(X.XCloseDisplay, C.c_int, P)
_sig(X.XStringToKeysym, UL, C.c_char_p)
_sig(X.XKeysymToKeycode, C.c_ubyte, P, UL)
_sig(X.XConnectionNumber, C.c_int, P)
_sig(Xext.XShmCreateImage, C.POINTER(XImage), P, P, C.c_uint, C.c_int, P, P, C.c_uint, C.c_uint)
_sig(Xext.XShmAttach, C.c_int, P, P)
_sig(Xext.XShmDetach, C.c_int, P, P)
_sig(Xext.XShmGetImage, C.c_int, P, UL, P, C.c_int, C.c_int, UL)
_sig(Xtst.XTestFakeKeyEvent, C.c_int, P, C.c_uint, C.c_int, UL)
_sig(Xtst.XTestFakeButtonEvent, C.c_int, P, C.c_uint, C.c_int, UL)
_sig(Xtst.XTestFakeMotionEvent, C.c_int, P, C.c_int, C.c_int, C.c_int, UL)
_sig(Xdmg.XDamageQueryExtension, C.c_int, P, P, P)
_sig(Xdmg.XDamageCreate, UL, P, UL, C.c_int)
_sig(libc.shmget, C.c_int, C.c_int, C.c_size_t, C.c_int)
_sig(libc.shmat, P, C.c_int, P, C.c_int)
_sig(libc.shmdt, C.c_int, P)
_sig(libc.shmctl, C.c_int, C.c_int, C.c_int, P)


def connect(name):
    d = X.XOpenDisplay(name.encode())
    if not d:
        raise SystemExit(f"no X screen at {name}")
    return d


class Hands:
    """Real key and mouse events, as a keyboard and a mouse would send them."""

    def __init__(self, name):
        self.d = connect(name)

    def move(self, x, y):
        Xtst.XTestFakeMotionEvent(self.d, 0, int(x), int(y), 0)
        X.XFlush(self.d)

    def button(self, n, down):
        Xtst.XTestFakeButtonEvent(self.d, n, down, 0)
        X.XFlush(self.d)

    def click(self, x, y, times=1):
        """Returns the moment of the last press. The pointer rests on the spot first, so hover is not timed."""
        self.move(x, y)
        time.sleep(0.12)
        for i in range(times):
            t = time.monotonic()
            self.button(1, 1)
            self.button(1, 0)
            if i + 1 < times:
                time.sleep(0.06)
        return t

    def wheel(self, down=True):
        b = 5 if down else 4
        self.button(b, 1)
        self.button(b, 0)

    def key(self, name, *mods):
        codes = [X.XKeysymToKeycode(self.d, X.XStringToKeysym(k.encode())) for k in (*mods, name)]
        for c in codes[:-1]:
            Xtst.XTestFakeKeyEvent(self.d, c, 1, 0)
        t = time.monotonic()
        Xtst.XTestFakeKeyEvent(self.d, codes[-1], 1, 0)
        for c in reversed(codes):
            Xtst.XTestFakeKeyEvent(self.d, c, 0, 0)
        X.XFlush(self.d)
        return t


NAMES = {" ": "space", ".": "period", "/": "slash", ":": "colon", "-": "minus"}


class Eye:
    """Pictures of one region of the screen, through shared memory."""

    def __init__(self, name, box=(0, 0, 1280, 800), step=2):
        self.x, self.y, x1, y1 = (int(v) for v in box)
        w, h = x1 - self.x, y1 - self.y
        self.d, self.step, self.shm = connect(name), step, Shm()
        self.im = Xext.XShmCreateImage(self.d, X.XDefaultVisual(self.d, 0), 24, 2, None, C.byref(self.shm), w, h)
        size = self.im.contents.bytes_per_line * h
        self.shm.shmid = libc.shmget(0, size, 0o1600)
        self.shm.shmaddr = libc.shmat(self.shm.shmid, None, 0)
        self.im.contents.data = self.shm.shmaddr
        Xext.XShmAttach(self.d, C.byref(self.shm))
        X.XSync(self.d, 0)
        libc.shmctl(self.shm.shmid, 0, None)  # gone as soon as both sides let go
        raw = np.ctypeslib.as_array(C.cast(self.shm.shmaddr, C.POINTER(C.c_uint8)), (h, w, 4))
        self.view = raw[::step, ::step, 1]
        self.root = X.XDefaultRootWindow(self.d)

    def look(self):
        """The green channel, which is most of what the eye calls brightness, at every `step`th point."""
        Xext.XShmGetImage(self.d, self.root, self.im, self.x, self.y, 0xFFFFFFFF)
        return self.view.astype(np.int16)

    def close(self):
        Xext.XShmDetach(self.d, C.byref(self.shm))
        X.XCloseDisplay(self.d)
        libc.shmdt(self.shm.shmaddr)


class Repaints:
    """The moments at which anything on the screen was drawn. Draws less than 2 ms apart are one frame."""

    def __init__(self, name):
        self.d = connect(name)
        ev, err = C.c_int(), C.c_int()
        Xdmg.XDamageQueryExtension(self.d, C.byref(ev), C.byref(err))
        Xdmg.XDamageCreate(self.d, X.XDefaultRootWindow(self.d), 0)
        X.XSync(self.d, 0)
        self.buf = C.create_string_buffer(192)

    def watch(self, until, stop):
        import select
        fd, times = X.XConnectionNumber(self.d), []
        while (left := until - time.monotonic()) > 0 and not stop.is_set():
            if not X.XPending(self.d):
                select.select([fd], [], [], min(left, 0.05))
            t = time.monotonic()
            hit = False
            while X.XPending(self.d):
                X.XNextEvent(self.d, self.buf)
                hit = True
            if hit and (not times or t - times[-1] > 0.002):
                times.append(t)
        return times

    def close(self):
        X.XCloseDisplay(self.d)
