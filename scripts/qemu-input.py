#!/usr/bin/env python3
"""Drive the compositor's Linux build in QEMU with real key chords, and judge what clients were TOLD.

usage: qemu-input.py <bindir> <outdir> <scenario>
  <bindir> holds static `aethersafha`, `init` (programs/qemu_init.cyr), `focus_client`, and
  `hostile_client`, `silent_client`, `stall_client`, `leave_client`, `clip_client` and `chords_client`
  (programs/focus_client.cyr built with -D AE_HOSTILE, -D AE_SILENT, -D AE_STALL, -D AE_LEAVE, -D AE_CLIP and
  -D AE_CHORDS). scripts/qemu-linux-input.sh builds them.
  scenario `focus`   — two focus_clients; screendumps after: start, Ctrl+Tab, Ctrl+F6, Ctrl+Tab, Ctrl+Tab
  scenario `hostile` — a hostile_client (stride 4) and one focus_client; one screendump
  scenario `sigint`  — two focus_clients, then SIGINT from PID 1 instead of Ctrl+Q: the teardown must run
    (0.17.1 fails it: KILLED by signal 2; with the child's mask reset removed, the clients read SigBlk 2)
  scenario `drag`    — two focus_clients and a USB mouse; the focused window is dragged by its titlebar,
    then pressed on its left edge (0.17.4: pointer routing moved to src/route.cyr). Then its left edge is held once more,
    and Ctrl+F5 comes while the button is down: it is maximized and stays so. Through 0.19.8 the next motion undid that.
    Over each edge the pointer shows which way it goes, and with an edge held it does so wherever it is. Through 0.20.0 it was
    the arrow there. Then it stands still on the bare background, and its edge is what one layer makes of it.
  scenario `silent`  — a focus_client, a `silent_client` (-D AE_SILENT: connects, sends nothing) and a
    `stall_client` (-D AE_STALL: sends CREATE_SURFACE, then nothing). The desktop must keep running: a
    Ctrl+Tab while they are connected is handled, both are disconnected at the 10 s handshake budget (the
    stalled one's surface withdrawn; its window never reached the screen), focus still moves, and Ctrl+Q
    exits 0. Through 0.17.5 the compositor waited on such a client forever (roadmap D12): 0.17.5's binary,
    with setu 0.8.11 or with only the pin moved to 0.8.12, stops at the second accept and fails five of the
    seven checks the scenario had then.
  scenario `gone`    — a `leave_client` (-D AE_LEAVE: presents, runs 6 s, presents a last frame, exits) and a
    focus_client. The window stays with that last frame, its title bar says "(gone)", and the live client's
    title bar does not change. Through 0.18.2 both title bars read the same after it had gone. The desktop waits for its
    program, and says in the log how that ended.
  scenario `panel`   — two focus_clients and a USB mouse; the focused window is maximized (Ctrl+F5), then the
    panel's right end is clicked, then the window's close button. Through 0.18.3 the panel covered the
    titlebar and the click on the panel closed the window.
  scenario `list`    — two focus_clients and a USB mouse. The other client's entry in the window list is clicked, then its
    window is put away (Ctrl+F6) and its entry clicked again, then the panel is clicked where there is no entry.
    Through 0.19.2 the panel had no list, and a click on it did nothing.
  scenario `leave`   — two focus_clients and a USB mouse. Ctrl+Q is held for two seconds, Esc, then "Leave" is clicked and
    the first choice after it. Through 0.19.3 Ctrl+Q ended the desktop at once.
  scenario `launcher` — two focus_clients and a USB mouse. The mark in the corner, a click beside it, a program, a window, the
    theme and quitting, each found by typing. Through 0.19.5 it listed programs only, by the arrow keys.
  scenario `settings` — two focus_clients. Ctrl+F3 and quit; the desktop is started again and is in that theme. Then its
    settings file is edited while it runs: another theme, a line that is wrong, and one that is right. Then the pointer, which
    stands still in the middle: the other arrow, a wrong line, the first one, and the line taken out, each in another theme's
    colours and compared pixel by pixel.
  scenario `clipboard` — two clip_clients (setu 0.10.0, takhti). Ctrl+C in the focused one, Ctrl+Tab to the other,
    Ctrl+V there: 3,000 bytes arrive as they were. Ctrl+Z reaches neither, and a bare C is a key without Ctrl.
  scenario `super`   — two clip_clients, which log every key they get. A tap of either Super key opens the launcher and the next
    one shuts it. Super+C and Super+V reach nobody. Super+Up maximizes and restores, Super+H puts the window away, Super+Tab
    brings it back, Super+Q asks and once more quits. Through 0.19.9 Super did nothing, and each of those keys was typed into the
    client.
  scenario `chords`  — a clip_client, a chords_client and a USB mouse. Ctrl+L, Ctrl+D, Ctrl+W and Ctrl+Shift+T reach the second
    one, each with what is held, and Ctrl+F5 maximizes it and does not. When the launcher opens and shuts within one frame it is
    told that the keyboard was away, or it would hold a letter for good that was let go in between. Its title stands behind the
    desktop's name for it in the title bar and on the panel; another one, made of an escape sequence, a mark of direction and
    another window's words, is one line of plain text there and is in no line of the log. The pointer is a hand over its
    content and the arrow over its title bar, and when it hides it, it is hidden over its content alone. The other client,
    which asked for none of it, gets Ctrl+C and no Ctrl+L. Through 0.19.9 the chords_client was told nothing: no key with
    Ctrl, no title, the arrow.
Exit: 0 PASS · 1 FAIL · 2 could not run.

⭐ THE ORACLES ARE OUTSIDE THE COMPOSITOR. QEMU's `screendump` reads the emulated VGA device, and each
focus_client draws its border BRIGHT green (0,255,0) only after the compositor has sent it
SETU_INPUT_FOCUS(1), DIM (0,48,0) after (0) — so a picture shows which client was TOLD it has focus.
Every client also logs each change to the serial console with its window id.
⛔ EVERY CHECK BELOW FAILS ON 0.16.29 (verified when this was written, 2026-10-09): after Ctrl+Tab the
window that lost focus kept its bright border, Ctrl+F6 told nobody anything, the minimized window never
came back, and the stride-4 client got the compositor killed by SIGSEGV. A check that passes on the
broken build is not a check.
⚠ The Linux build also hosts a mehman demo guest ("echo (foreign)") at boot, so there are THREE windows here, and the
guest's was opened first. The two clients were used last, so Ctrl+Tab goes between them.
"""
import gzip, json, os, re, socket, subprocess, sys, tempfile, time

KERNEL = os.environ.get("AE_QEMU_KERNEL", "/boot/vmlinuz-linux")
OVMF = os.environ.get("AE_QEMU_OVMF", "/usr/share/edk2/x64/OVMF.4m.fd")
BRIGHT, DIM = b"\x00\xff\x00", b"\x00\x30\x00"
ORANGE = b"\xff\x80\x00"  # the border of leave_client's last frame
PANEL_ROWS = 40          # the shell panel's gauges change on their own; never judge pixels up there
DRAG_DX, DRAG_DY = 120, 70   # the `drag` scenario's titlebar drag: small enough that no clamp is reached
LEFT_DX = -60            # ...and its drag of the window's left edge, outwards
HOME = -4000             # a relative move this far left and up parks the cursor on (0, 0): it clamps there
TITLEBAR_H = 30          # src/window.cyr: the titlebar is the rows ABOVE a window's content rect
PANEL_H = 26             # src/window.cyr: the shell panel's rows, which no window may use
LIST_X = 46              # src/shell_render.cyr render_window_list: where the window list starts, beside the mark
LNCH_W, LNCH_LIST_Y, LNCH_ROW = 640, 47, 22      # src/launcher.cyr: its width, its first row and the height of each
LEAVE_TOP = 8            # src/leave.cyr lv_top: the Leave panel is an eighth of the way down below the shell panel,
LEAVE_PAD, LEAVE_ROW = 14, 22    # and its choices begin LEAVE_PAD under its top, LEAVE_ROW each
INK = b"\xe7\xe9\xef"    # rupa's MUDRA dark `ink`: the colour of the close button's cross
BUDGET_MS = 10000        # src/setu_clients.cyr AE_HS_BUDGET_MS: an accepted client's handshake budget
TITLE_X, FONT_ADV = 6, 9 # src/render.cyr: where a title bar's text begins in it, and how far apart its characters are
# The compositor's disconnect lines at that budget, by how far the handshake got (ae_client_accepted_say).
BUDGET_SILENT = "accepted client: sent nothing within the handshake budget -- disconnected, ms since accept:"
BUDGET_STALL = ("accepted client: sent create_surface, then nothing within the handshake budget -- "
                "disconnected, ms since accept:")


def cpio_newc(entries):
    """A minimal `newc` cpio writer, so the harness needs no `cpio` binary. entries: (name, mode, data)."""
    out = bytearray()
    for ino, (name, mode, data) in enumerate(entries + [("TRAILER!!!", 0, b"")], start=1):
        data = data or b""
        nb = name.encode() + b"\0"
        hdr = "070701" + "".join("%08X" % v for v in (
            ino, mode, 0, 0, 1, int(time.time()), len(data), 0, 0, 0, 0, len(nb), 0))
        out += hdr.encode() + nb + b"\0" * ((4 - (len(hdr) + len(nb)) % 4) % 4)
        out += data + b"\0" * ((4 - len(data) % 4) % 4)
    return bytes(out)


def build_initramfs(bindir, path):
    ents = [("proc", 0o40755, None), ("sys", 0o40755, None), ("dev", 0o40755, None)]
    for name in ("init", "aethersafha", "focus_client", "hostile_client", "silent_client", "stall_client",
                 "leave_client", "clip_client", "chords_client"):
        ents.append((name, 0o100755, open(os.path.join(bindir, name), "rb").read()))
    with gzip.open(path, "wb", compresslevel=1) as f:
        f.write(cpio_newc(ents))


class QMP:
    def __init__(self, path):
        self.s = None
        for _ in range(300):
            try:
                s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
                s.connect(path)
                self.s = s
                break
            except OSError:
                time.sleep(0.05)
        if self.s is None:
            raise RuntimeError("QMP socket never appeared")
        self.s.settimeout(30)
        self.f = self.s.makefile("r")
        self.f.readline()
        self.cmd("qmp_capabilities")

    def cmd(self, name, **args):
        msg = {"execute": name}
        if args:
            msg["arguments"] = args
        self.s.sendall((json.dumps(msg) + "\n").encode())
        while True:
            line = self.f.readline()
            if not line:
                return None
            try:
                obj = json.loads(line)
            except ValueError:
                continue
            if "return" in obj or "error" in obj:       # skip asynchronous events
                return obj

    def chord(self, *keys):
        # ⭐ One send-key with several qcodes presses them TOGETHER: a chord through the guest's evdev.
        self.cmd("send-key", keys=[{"type": "qcode", "data": k} for k in keys], **{"hold-time": 250})

    # ⭐ The pointer goes through QEMU's own input layer too (`input-send-event`, as qemu-sendkey.py does):
    # the emulated USB mouse -> the guest's evdev -> bhumi. ⚠ It is RELATIVE, so a position is reached by
    # parking the cursor at (0, 0) first (`HOME`) and moving from there.
    def rel(self, dx, dy):
        self.cmd("input-send-event", events=[{"type": "rel", "data": {"axis": "x", "value": dx}},
                                             {"type": "rel", "data": {"axis": "y", "value": dy}}])

    def key(self, name, down):
        self.keys((name, down))

    # ⚠ Several in ONE command are in the guest at once, and nearly always in one poll of the frame loop.
    def keys(self, *edges):
        self.cmd("input-send-event", events=[{"type": "key", "data": {"down": down, "key": {"type": "qcode", "data": name}}}
                                             for name, down in edges])

    def btn(self, down):
        self.cmd("input-send-event", events=[{"type": "btn", "data": {"down": down, "button": "left"}}])

    def dump(self, path):
        if os.path.exists(path):
            os.remove(path)
        self.cmd("screendump", filename=path)
        for _ in range(100):
            if os.path.exists(path) and os.path.getsize(path) > 0:
                n = os.path.getsize(path)
                time.sleep(0.1)
                if os.path.getsize(path) == n:
                    return True
            time.sleep(0.05)
        return False


def read_ppm(path):
    data = open(path, "rb").read()
    parts, i = [], 0
    while len(parts) < 4:                               # magic, width, height, maxval
        while data[i:i + 1].isspace():
            i += 1
        j = i
        while not data[j:j + 1].isspace():
            j += 1
        parts.append(data[i:j])
        i = j
    return int(parts[1]), int(parts[2]), data[i + 1:]


def pixels_of(img, rgb):
    """The set of pixel indices with exactly this colour, below the panel."""
    w, _, px = img
    found, start = set(), PANEL_ROWS * w * 3
    while True:
        k = px.find(rgb, start)
        if k < 0:
            return found
        if k % 3 == 0:
            found.add(k // 3)
            start = k + 3
        else:
            start = k + 1


def bbox(img, rgb):
    """(x0, y0, x1, y1), inclusive, of the pixels of this colour below the panel; None when there are none."""
    w = img[0]
    pts = pixels_of(img, rgb)
    if not pts:
        return None
    xs, ys = [i % w for i in pts], [i // w for i in pts]
    return min(xs), min(ys), max(xs), max(ys)


def changed(a, b):
    """Pixel indices (below the panel) whose colour differs between two shots of one size."""
    w, h, pa = a
    pb = b[2]
    return {i for i in range(PANEL_ROWS * w, w * h) if pa[3 * i:3 * i + 3] != pb[3 * i:3 * i + 3]}


def same_fraction(a, b, region):
    if not region:
        return 0.0
    pa, pb = a[2], b[2]
    return sum(1 for i in region if pa[3 * i:3 * i + 3] == pb[3 * i:3 * i + 3]) / len(region)


def same_shifted(a, b, x0, y0, w, h, dx):
    """The fraction of the w x h rect at (x0, y0) in shot `a` that reappears in shot `b` dx columns over."""
    wa, ha, pa = a
    pb = b[2]
    n = same = 0
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            if 0 <= x < wa and 0 <= x + dx < wa and 0 <= y < ha:
                n += 1
                i, j = 3 * (y * wa + x), 3 * (y * wa + x + dx)
                same += pa[i:i + 3] == pb[j:j + 3]
    return same / n if n else 0.0


def title_cells(img, x, y, n):
    """The ink of the first `n` caption cells of the window whose CONTENT starts at (x, y): one set of (dx, dy) per
    9 x 16 cell (src/render.cyr: TITLE_PAD 6, FONT_ADV 9, the glyph row centred in the titlebar). A pixel is ink
    when it is not the titlebar's own colour, read just left of the caption."""
    w, _, px = img
    top, left = y - TITLEBAR_H + (TITLEBAR_H - 16) // 2, x + 6

    def at(px_x, px_y):
        i = 3 * (px_y * w + px_x)
        return px[i:i + 3]
    bg = at(x + 3, top)
    return [{(dx, dy) for dy in range(16) for dx in range(9) if at(left + 9 * c + dx, top + dy) != bg}
            for c in range(n)]


# ⭐ TEXT IS READ OFF THE SCREEN with the VGA font, from the table in kashi that the compositor draws with: what is drawn
# for which letter is the font's, and which letters are drawn, and where, is what is judged.
def read_font(path):
    font = {}
    for ch, hi, lo in re.findall(r"kashi_fset16\((0x[0-9A-Fa-f]+), (0x[0-9A-Fa-f]+), (0x[0-9A-Fa-f]+)\)", open(path).read()):
        rows = (int(hi, 16) << 64 | int(lo, 16)).to_bytes(16, "big")
        font[int(ch, 16)] = {(x, y) for y in range(16) for x in range(8) if rows[y] >> (7 - x) & 1}
    return font


def find_text(img, font, text, top, x0=0, more=0):
    """The column at which `text` (ASCII) is drawn with its glyph rows starting at `top`, or None. A place counts when all its
    lit pixels have one colour and none of the others has it, and there is a blank cell before it, as far as the screen
    goes, and, without `more`, behind it."""
    w, _, px = img
    lit = {(FONT_ADV * i + x, y) for i, c in enumerate(text) for x, y in font[ord(c)]}
    wide = FONT_ADV * (len(text) + 1 - more)
    for x in range(x0, w - wide + 1):
        col = None
        for (dx, dy) in lit:
            i = 3 * ((top + dy) * w + x + dx)
            if col is None:
                col = px[i:i + 3]
            elif px[i:i + 3] != col:
                break
        else:
            if all(px[3 * ((top + dy) * w + x + dx):][:3] != col for dy in range(16)
                   for dx in range(max(-FONT_ADV, -x), wide) if (dx, dy) not in lit):
                return x
    return None


# ⭐ THE POINTERS ARE READ OUT OF src/pointers.cyr, and the colours out of the library that the desktop has them from, so
# that there is no second copy of either here.
def pointer_art():
    """name -> (the body's coverage, the rim's, the hotspot). A coverage is a digit a pixel, 0 to 15, by (x, y)."""
    src = open("src/pointers.cyr").read()
    num = {k: int(v) for k, v in re.findall(r"(PTR_\w+) = (\d+);", src)}
    wide, art = num["PTR_W"], {}
    for name, what, text in re.findall(r"var PTR_(\w+)_(BODY|RIM) = ([^;]*);", src):
        digits = "".join(re.findall(r'"([0-9a-f]*)"', text))
        if len(digits) != wide * num["PTR_H"]:
            raise RuntimeError("src/pointers.cyr: %s %s has %d digits" % (name, what, len(digits)))
        art.setdefault(name.lower(), {})[what] = {(i % wide, i // wide): int(c, 16) for i, c in enumerate(digits)}
    return {n: (a["BODY"], a["RIM"], (num["PTR_%s_X" % n.upper()], num["PTR_%s_Y" % n.upper()])) for n, a in art.items()}


def pointer_colours(theme):
    """The body's colour and the rim's in `theme`: its ink, and its background or, on a light one, a window's colour."""
    m = re.search(r'rupa_theme_new\("%s", ([01]),\s*0x(\w{6}), 0x(\w{6}), 0x(\w{6}), 0x(\w{6}),\s*0x(\w{6})' % re.escape(theme),
                  open("lib/rupa.cyr").read())
    dark, bg, _, widget, _, ink = m.groups()
    return bytes.fromhex(ink), bytes.fromhex(bg if dark == "1" else widget)


def blended(over, colour, cov):
    return [(o * (15 - cov) + c * cov) / 15 for o, c in zip(over, colour)]


def pointer_off(img, x, y, name, theme, ground=None):
    """How many pixels are not those of the pointer `name` standing at (x, y), and how many were looked at. ⭐ Under any part of
    the body the rim is whole, so those pixels are known whatever lies under them. Those with a part of the rim alone need the
    colour of the `ground`, and are looked at only when it is given."""
    w, h, px = img
    body, rim, hot = pointer_art()[name]
    ink, edge = pointer_colours(theme)
    off = seen = 0
    for p, r in rim.items():
        sx, sy = x - hot[0] + p[0], y - hot[1] + p[1]
        if not (0 <= sx < w and 0 <= sy < h) or (r < 15 and ground is None):
            continue
        want = blended(blended(ground or edge, edge, r), ink, body[p])
        seen += 1
        off += any(abs(a - b) > 1 for a, b in zip(px[3 * (sy * w + sx):][:3], want))
    return off, seen


def pointer_at(img, x, y, theme="mudra-dark"):
    """Which pointer stands at (x, y): its name, or None."""
    names = [n for n in pointer_art() for off, seen in [pointer_off(img, x, y, n, theme)] if off == 0 and seen > 40]
    return "+".join(names) or None


def ground_at(img, x, y):
    """The one colour around the place of a pointer at (x, y), or None when there are more."""
    w, _, px = img
    ring = {px[3 * ((y + j) * w + x + i):][:3] for i in range(-14, 26) for j in range(-14, 28) if i in (-14, 25) or j in (-14, 27)}
    return tuple(ring.pop()) if len(ring) == 1 else None


def montage(shots, path):
    pngs = []
    for p in shots:
        png = p[:-4] + ".png"
        if subprocess.run(["magick", p, "-crop", "560x420+0+0", "+repage", png],
                          capture_output=True).returncode == 0:
            pngs.append(png)
    if pngs:
        subprocess.run(["magick"] + pngs + ["+append", path], capture_output=True)


def main():
    bindir, outdir = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
    scenario = sys.argv[3]
    os.makedirs(outdir, exist_ok=True)
    ird = os.path.join(outdir, "initramfs.gz")
    build_initramfs(bindir, ird)
    serial = os.path.join(outdir, "serial.log")
    if os.path.exists(serial):
        os.remove(serial)
    if scenario in ("focus", "drag", "panel", "list", "leave", "launcher"):
        gargs = "--frames 0 --client /focus_client --client /focus_client"
    elif scenario == "hostile":
        gargs = "--frames 0 --client /hostile_client --client /focus_client"
    elif scenario == "sigint":
        # ⭐ `--sigint-port` is qemu_init's: a line on the guest's ttyS1 makes PID 1 report the masks and
        # kill(compositor, SIGINT) — from OUTSIDE the compositor, like `kill -INT <pid>`. (A tty Ctrl+C
        # would signal the whole foreground group, clients included; this models the compositor's half.)
        gargs = "--sigint-port --frames 0 --client /focus_client --client /focus_client"
    elif scenario == "silent":
        gargs = "--frames 0 --client /focus_client --client /silent_client --client /stall_client"
    elif scenario == "gone":
        gargs = "--frames 0 --client /leave_client --client /focus_client"
    elif scenario in ("clipboard", "super"):
        gargs = "--frames 0 --client /clip_client --client /clip_client"
    elif scenario == "chords":
        gargs = "--frames 0 --client /clip_client --client /chords_client"
    elif scenario == "settings":
        # ⭐ `--settings-port` is qemu_init's: it starts the desktop twice, with HOME=/, and writes what comes in on the guest's
        # ttyS1 to the settings file.
        gargs = "--settings-port --frames 0 --client /focus_client --client /focus_client"
    else:
        print("unknown scenario", scenario)
        return 2

    def log():
        return open(serial, errors="replace").read() if os.path.exists(serial) else ""

    qmp_path = tempfile.mktemp(prefix="ae-input-qmp.")
    sig_path = tempfile.mktemp(prefix="ae-input-sig.")
    extra = ["-serial", "unix:%s,server,nowait" % sig_path] if scenario in ("sigint", "settings") else []
    if scenario in ("drag", "panel", "list", "leave", "launcher", "chords"):
        # ⚠ A USB mouse, because the guest kernel builds usbhid in and psmouse as a module the initramfs
        # does not carry. Only the pointer scenarios get one, so the others boot exactly as they always have.
        extra = ["-device", "qemu-xhci,id=xhci", "-device", "usb-mouse,bus=xhci.0"]
    q = subprocess.Popen([
        "qemu-system-x86_64", "-enable-kvm", "-m", "512", "-smp", "2", "-bios", OVMF,
        "-kernel", KERNEL, "-initrd", ird,
        "-append", "console=tty0 console=ttyS0 rdinit=/init -- " + gargs,
        "-vga", "std", "-display", "none", "-serial", "file:" + serial,
        "-qmp", "unix:%s,server,nowait" % qmp_path, "-no-reboot"] + extra,
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    shots, marks, failures = [], [], []
    try:
        qmp = QMP(qmp_path)
        t0 = time.time()
        if scenario == "silent":
            # ⭐ The honest client presents, and the other two connect 1.5 s later (focus_client.cyr).
            # ⚠ The STALL line is printed BEFORE its reply is read, so a compositor that never serves
            # it still gets this far — and is then judged, not reported as "could not run".
            need = (" presented\n", "SILENT -- connected", "STALL -- sent create_surface")
            while time.time() - t0 < 40:
                if all(k in log() for k in need) or q.poll() is not None:
                    break
                time.sleep(0.1)
            if not ("SILENT -- connected" in log() and "STALL -- sent create_surface" in log()):
                print("  ⚠  the silent and stalled clients never connected — cannot judge (see %s)" % serial)
                return 2
        else:
            while time.time() - t0 < 40:                 # both clients announce their present
                if log().count(" presented\n") >= 2 or q.poll() is not None:
                    break
                time.sleep(0.1)
            if log().count(" presented\n") < 2:
                print("  ⚠  the clients never both presented — cannot judge (see %s)" % serial)
                return 2
        time.sleep(2.0 if scenario != "silent" else 1.0)   # let the compositor composite a few frames

        def shot(name):
            p = os.path.join(outdir, name + ".ppm")
            try:
                ok = qmp.dump(p)
            except OSError:
                ok = False
            marks.append(len(log()))
            shots.append(p if ok else None)

        def img_w():
            return read_ppm(shots[0])[0] if shots and shots[0] else 0

        # ⚠ NOT ONE PICTURE SOME TIME AFTER THE MOVE: on a busy machine the pointer is not there yet. Pictures are taken for
        # up to `secs`, until one has a pointer at the place, and the last is judged.
        def peek(name, x, y, theme="mudra-dark", secs=10):
            """Which pointer stands at (x, y), and the picture that says so, which is looked at for nothing else."""
            p = os.path.join(outdir, name + ".ppm")
            end = time.time() + secs
            while True:
                try:
                    img = read_ppm(p) if qmp.dump(p) else None
                except OSError:
                    return None, None
                got = pointer_at(img, x, y, theme) if img else None
                if got or time.time() > end:
                    return got, img
                time.sleep(0.2)

        # ⛔ WAITING IS NOT ENOUGH FOR A MOVE OF ITS OWN. The mouse reports at most 127 px at a time, so HOME is 32 reports, and a
        # move that comes before the last of them is added to the rest: the pointer stops short of the place, or stays in the
        # corner. A pointer that does not come is sent again, with more time in the corner.
        def aim(name, x, y, theme="mudra-dark"):
            """The pointer goes to (x, y), by way of the corner. -> as `peek`."""
            for wait in (0.5, 1.5, 4.0):
                try:
                    qmp.rel(HOME, HOME)
                    time.sleep(wait)
                    qmp.rel(x, y)
                except OSError:
                    return None, None
                got, img = peek(name, x, y, theme, 1 + 2 * wait)
                if got:
                    break
            return got, img

        def gesture(x, y, dx, dy):
            # From the parked cursor to (x, y): press, move by (dx, dy), release, and park it again.
            # ⚠ A pause after each, so no two land in one bhumi poll: a press folded into the same poll as
            # the motion after it is a press at the wrong place.
            for step in ((qmp.rel, x, y), (qmp.btn, True), (qmp.rel, dx, dy), (qmp.btn, False),
                         (qmp.rel, HOME, HOME)):
                try:
                    step[0](*step[1:])
                except OSError:
                    pass
                time.sleep(0.8)

        # ⭐ WHO HAS THE KEYBOARD IS READ FROM THE CONSOLE: the window that was told last that it gained focus. None while the
        # desktop itself has the keys.
        def holder():
            # ⚠ By window, because the lines of two clients cross: "2 GAINED" can come after "3 GAINED" and before
            # "2 lost".
            last = dict(re.findall(r"focus_client: window (\d+) focus (GAINED|lost)", log().replace("\r", "")))
            have = [w for w, what in last.items() if what == "GAINED"]
            return have[0] if len(have) == 1 else None

        def press(*keys):
            qmp.chord(*keys)
            time.sleep(1.2)

        if scenario in ("drag", "panel", "list", "leave", "launcher", "chords"):
            try:
                qmp.rel(HOME, HOME)                  # park the cursor at (0, 0), clear of every window
            except OSError:
                pass
            time.sleep(1.0)
        steps = [("1-start", None)]
        if scenario == "focus":
            steps += [("2-ctrl-tab", ("ctrl", "tab")), ("3-ctrl-f6", ("ctrl", "f6")),
                      ("4-ctrl-tab", ("ctrl", "tab")), ("5-ctrl-tab", ("ctrl", "tab"))]
        if scenario == "silent":
            # ⭐ The Ctrl+Tab lands while the silent client is connected and well inside its 10 s budget.
            steps += [("2-ctrl-tab", ("ctrl", "tab"))]
        if scenario == "panel":
            steps += [("2-maximized", ("ctrl", "f5"))]
        for name, keys in steps:
            if keys:
                try:
                    qmp.chord(*keys)
                except OSError:
                    pass
                time.sleep(1.5)
            shot(name)
        if scenario == "silent":
            # Wait out the budget: both clients are disconnected and each logs the end of its wait.
            t1 = time.time()
            while time.time() - t1 < 25:
                full_now = log()
                if (BUDGET_SILENT in full_now and BUDGET_STALL in full_now
                        and "SILENT -- the compositor closed" in full_now
                        and "STALL -- the compositor closed" in full_now):
                    break
                time.sleep(0.2)
            time.sleep(1.0)
            shot("3-retired")
            try:
                qmp.chord("ctrl", "tab")
            except OSError:
                pass
            time.sleep(1.5)
            shot("4-ctrl-tab")
        if scenario == "list":
            # ⭐ WHO HAS THE KEYBOARD IS READ FROM THE CONSOLE, as in `clipboard`: what the clients were told, not what the
            # compositor thinks. The entries' places are not known here, so the panel is clicked along its length until
            # the other client says that it has the keyboard, and that place is used from then on.
            def told():
                last = dict(re.findall(r"focus_client: window (\d+) focus (GAINED|lost)", log().replace("\r", "")))
                have = [w for w, what in last.items() if what == "GAINED"]
                return have[0] if len(have) == 1 else None

            def click(x):
                gesture(x, PANEL_H // 2, 0, 0)
                time.sleep(0.7)

            list_first = told()
            list_at = None
            for x in range(LIST_X + 4, LIST_X + 700, 36):
                click(x)
                if told() not in (None, list_first):
                    list_at = x
                    break
            list_second = told()
            shot("2-clicked")
            if list_at is not None:
                qmp.chord("ctrl", "f6")
                time.sleep(1.5)
            list_away = told()
            shot("3-put-away")
            if list_at is not None:
                click(list_at)
            list_back = told()
            shot("4-clicked-again")
            click(img_w() - 150)                     # on the clock
            list_still = told()
            shot("5-beside")
        if scenario == "clipboard":
            # Ctrl+Tab goes through three windows here, so it is pressed until the other one has it.
            def to_the_other(this):
                for _ in range(4):
                    press("ctrl", "tab")
                    if holder() not in (None, this):
                        return holder()
                return None

            first = holder()
            press("ctrl", "v")                        # nothing there yet
            press("ctrl", "c")
            press("ctrl", "z")
            press("c")
            second = to_the_other(first)
            press("ctrl", "v")
            press("ctrl", "c")
            press("ctrl", "v")                        # its own
            third = to_the_other(second)
            press("ctrl", "v")
            clip = (first, second, third)
            shot("2-pasted")
        if scenario == "super":
            def heard():
                return re.findall(r"focus_client: window (\d+) ((?:Ctrl\+)?key \d+)", log().replace("\r", ""))

            first = holder()
            taps = []
            for side in ("meta_l", "meta_l", "meta_r", "meta_r"):
                press(side)
                taps.append(holder())
            press("meta_l", "c")
            press("meta_l", "v")
            swallowed = heard()
            press("meta_l", "up")
            shot("2-super-up")
            press("meta_l", "up")
            shot("3-super-up-again")
            press("meta_l", "h")
            away = holder()
            shot("4-super-h")
            tabs = 0
            while tabs < 4 and holder() != first:    # it goes through three windows
                press("meta_l", "tab")
                tabs += 1
            back = holder()
            shot("5-super-tab")
            press("c")
            typed_c = heard()
            press("meta_l", "q")
            in_leave = [holder()]
            press("meta_l")                          # the Leave panel has every key
            in_leave.append(holder())
            still_up = "at exit" not in log()
            press("meta_l", "q")
            t1 = time.time()
            while time.time() - t1 < 10 and "qemu_init: powering off" not in log():
                time.sleep(0.1)
        if scenario == "chords":
            def heard():
                """What the chords_client heard of keys that are no modifiers, and what the other one logged of its."""
                t = log().replace("\r", "")
                return ([(int(u), int(s)) for u, s in re.findall(r"window %s heard (\d+) with (\d+)" % asks, t) if int(u) < 224],
                        re.findall(r"window %s ((?:Ctrl\+)?key \d+)" % other, t))

            def point(x, y):
                qmp.rel(HOME, HOME)
                time.sleep(0.5)
                qmp.rel(x, y)
                time.sleep(0.8)

            def go_to(win):
                for _ in range(4):                   # it goes through three windows
                    had = holder()
                    if had == win:
                        return True
                    press("ctrl", "tab")
                    t1 = time.time()                 # ⚠ on a machine that is busy the clients say it late
                    while holder() == had and time.time() - t1 < 5:
                        time.sleep(0.1)
                return holder() == win

            m = re.search(r"window (\d+) is told that the desktop can (\d+)", log())
            asks, can = (m.group(1), int(m.group(2))) if m else (None, None)
            other = next((i for i in re.findall(r"window (\d+) presented", log()) if i != asks), None)
            had = [go_to(asks)]
            time.sleep(0.5)
            shot("2-has-it")
            at = bbox(read_ppm(shots[-1]), BRIGHT) or (100, 100, 200, 200)
            for keys in (("ctrl", "l"), ("ctrl", "d"), ("ctrl", "w"), ("ctrl", "shift", "t"), ("c",), ("meta_l", "x")):
                press(*keys)
            press("ctrl", "f5")
            shot("3-maximized")
            press("ctrl", "f5")
            keys_it = heard()[0]
            # ⭐ A LETTER IS HELD WHILE THE LAUNCHER OPENS AND SHUTS, with the letter let go in between and all of it in one
            # frame. Its release is the launcher's, so the client has to hear that the keyboard was away.
            at_once = []
            for _ in range(5):
                upto = len(log())
                qmp.key("a", True)
                time.sleep(0.2)
                qmp.keys(("meta_l", True), ("meta_l", False), ("a", False), ("meta_l", True), ("meta_l", False))
                time.sleep(1.0)
                at_once.append(re.findall(r"window %s (heard \d+ with \d+|focus \w+)" % asks, log()[upto:].replace("\r", "")))
            point(at[0] + 200, at[1] + 80)
            shot("4-over-its-content")
            point(at[0] + 200, at[1] - 15)
            shot("5-over-its-title-bar")
            press("ctrl", "t")
            press("ctrl", "n")
            point(at[0] + 200, at[1] + 80)
            shot("6-another-title")
            point(at[0] + 200, at[1] - 15)
            shot("7-hidden-over-its-content-alone")
            had.append(go_to(other))
            press("ctrl", "l")
            press("ctrl", "c")
            press("c")
            keys_other = heard()[1]
            shot("8-the-other-one")
            # ⚠ At 1,280 pixels the gauges leave three entries no room for a title. With this window closed there are
            # two.
            press("ctrl", "f4")
            shot("9-room-on-the-panel")
        if scenario == "gone":
            # The client leaves on its own, 6 s after its present; the compositor says when it has seen it go.
            t1 = time.time()
            while time.time() - t1 < 25 and "hung up -- its window stays" not in log():
                time.sleep(0.1)
            time.sleep(1.5)
            shot("2-gone")
        over = {}
        if scenario == "drag":
            # ⭐ AIM FROM THE PICTURE. The focused client's bright border is its content rect, so its
            # titlebar is the 30 rows above it and its left strip the first columns of it.
            box = bbox(read_ppm(shots[0]), BRIGHT) if shots[0] else None
            if box:
                gesture(box[0] + 60, box[1] - 15, DRAG_DX, DRAG_DY)
                shot("2-dragged")
                box2 = bbox(read_ppm(shots[1]), BRIGHT) if shots[1] else None
                if box2:
                    # ⭐ OVER EACH EDGE THE POINTER SAYS WHICH WAY IT GOES, and over the title bar and the content it does not. The
                    # client's picture is as large as its window here, so its edges are the window's.
                    mid = (box2[0] + box2[2]) // 2
                    for what, x, y in (("left", box2[0] + 2, box2[1] + 60), ("right", box2[2] - 2, box2[1] + 60), ("below", mid, box2[3] - 2),
                                       ("below-left", box2[0] + 2, box2[3] - 2), ("below-right", box2[2] - 2, box2[3] - 2),
                                       ("title", mid, box2[1] - 15), ("content", mid, box2[1] + 60)):
                        over[what] = aim("2-over-" + what, x, y)[0]
                    # ⛔ ON THE BARE BACKGROUND, WHICH NO FRAME PAINTS AGAIN, and in a light theme: there the rim is not the
                    # background's colour, and blended over itself in each of these frames it would be harder than once.
                    for _ in range(2):
                        qmp.chord("ctrl", "f3")
                        time.sleep(0.6)
                    aim("2-on-the-background", 60, 700, "mudra-light")
                    time.sleep(2.0)
                    got, im = peek("2-on-the-background", 60, 700, "mudra-light")
                    g = ground_at(im, 60, 700) if im else None
                    over["bare"] = (got, g, pointer_off(im, 60, 700, "arrow", "mudra-light", g) if g else None)
                    qmp.rel(HOME, HOME)
                    for _ in range(2):
                        qmp.chord("ctrl", "f3")
                        time.sleep(0.6)
                    gesture(box2[0] + 2, box2[1] + 80, LEFT_DX, 0)
                    shot("3-left-edge")
                box3 = bbox(read_ppm(shots[2]), BRIGHT) if len(shots) > 2 and shots[2] else None
                if box3:
                    aim("4-taken", box3[0] + 2, box3[1] + 80)
                    for step in ((qmp.btn, True), (qmp.rel, -20, 250)):
                        step[0](*step[1:])
                        time.sleep(0.8)
                    over["held"] = peek("4-held", box3[0] - 18, box3[1] + 330)[0]   # far below the window
                    for step in ((qmp.chord, "ctrl", "f5"), (qmp.rel, -20, 0)):
                        step[0](*step[1:])
                        time.sleep(0.8)
                    shot("4-maximized-held")
                    qmp.btn(False)
                    time.sleep(0.8)
        if scenario == "panel" and shots[0]:
            # 15 px in from the right edge: "Leave" on the panel's middle row, then the close button's middle.
            right = read_ppm(shots[0])[0] - 15
            gesture(right, PANEL_H // 2 - 1, 0, 0)
            qmp.chord("esc")                         # what that click opened
            time.sleep(1.0)
            shot("3-panel-click")
            gesture(right, PANEL_H + TITLEBAR_H // 2, 0, 0)
            shot("4-close-click")
        if scenario == "launcher" and shots[0]:
            # ⭐ WHO HAS THE KEYBOARD IS READ FROM THE CONSOLE, as in `list`. What is started and gone to is the compositor's log.
            def has():
                last = dict(re.findall(r"focus_client: window (\d+) focus (GAINED|lost)", log().replace("\r", "")))
                return sorted(w for w, what in last.items() if what == "GAINED")

            def typed(text):
                for ch in text:
                    qmp.cmd("send-key", keys=[{"type": "qcode", "data": {" ": "spc", "_": "minus"}.get(ch, ch)}], **{"hold-time": 80})
                    time.sleep(0.25)

            w, h = read_ppm(shots[0])[:2]
            top = PANEL_H + (h - PANEL_H) // LEAVE_TOP
            found = [has()]
            gesture(8, 8, 0, 0)                      # the mark, in the corner
            found.append(has())
            typed("zz")
            shot("2-up")
            gesture(w // 2, h - 40, 0, 0)            # beside it
            found.append(has())
            shot("3-shut")
            before = log().count(" presented\n")
            qmp.chord("ctrl", "f2")
            time.sleep(0.8)
            typed("focus")
            shot("4-typed")
            qmp.chord("ret")                         # the program of that name
            t1 = time.time()
            while time.time() - t1 < 15 and log().count(" presented\n") <= before:
                time.sleep(0.1)
            time.sleep(1.5)
            found.append(has())
            qmp.chord("ctrl", "f2")
            time.sleep(0.8)
            typed("setu")                            # three windows are called that: the first of them
            gesture(w // 2, top + LNCH_LIST_Y + LNCH_ROW + 11, 0, 0)      # and a click on the second
            time.sleep(0.8)
            found.append(has())
            shot("5-gone-to")
            qmp.chord("ctrl", "f2")
            time.sleep(0.8)
            typed("next th")
            qmp.chord("ret")
            time.sleep(1.0)
            shot("6-theme")
            qmp.chord("ctrl", "f2")
            time.sleep(0.8)
            typed("exit")                            # another word for it, and it asks
            qmp.chord("ret")
            time.sleep(1.0)
            asks = "at exit" not in log()
            shot("7-asks")
            qmp.chord("ret")
            t1 = time.time()
            while time.time() - t1 < 15 and "qemu_init: powering off" not in log():
                time.sleep(0.1)
        if scenario == "leave" and shots[0]:
            # ⭐ WHO HAS THE KEYBOARD IS READ FROM THE CONSOLE again. A key that is held repeats, so Ctrl+Q is held here for
            # longer than anybody holds it: it must open the panel, and nothing more.
            def told():
                last = dict(re.findall(r"focus_client: window (\d+) focus (GAINED|lost)", log().replace("\r", "")))
                return sorted(w for w, what in last.items() if what == "GAINED")

            w, h = read_ppm(shots[0])[:2]
            row = PANEL_H + (h - PANEL_H) // LEAVE_TOP + LEAVE_PAD + LEAVE_ROW // 2
            asked = [told()]
            for k, down in (("ctrl", True), ("q", True), (None, 2.0), ("q", False), ("ctrl", False)):
                qmp.key(k, down) if k else time.sleep(down)
            time.sleep(1.0)
            asked.append(told())
            shot("2-asked")
            qmp.chord("esc")
            time.sleep(1.0)
            asked.append(told())
            shot("3-back")
            gesture(w - 15, PANEL_H // 2, 0, 0)
            asked.append(told())
            shot("4-clicked")
            still_up = "at exit" not in log()
            # The first choice, which is quit: the only one there is on Linux.
            gesture(w // 2, row, 0, 0)
            t1 = time.time()
            while time.time() - t1 < 15 and "qemu_init: powering off" not in log():
                time.sleep(0.1)
        if scenario == "settings":
            # The panel's first pixels under the list's last entry are its colour, and each theme has its own.
            def ground():
                w = read_ppm(shots[-1])[0]
                k = 3 * (3 * w + w // 2)
                return tuple(read_ppm(shots[-1])[2][k:k + 3])

            def edit(text):
                port.sendall((text + "\n").encode())
                time.sleep(2.5)

            def quit_it():
                qmp.chord("ctrl", "q")
                time.sleep(0.8)
                qmp.chord("ctrl", "q")

            port = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            port.connect(sig_path)
            grounds = [ground()]
            qmp.chord("ctrl", "f3")
            time.sleep(1.0)
            shot("2-ctrl-f3")
            grounds.append(ground())
            quit_it()                                 # within its 1.5 s: the end of the desktop writes it
            t1 = time.time()
            while time.time() - t1 < 25 and log().count(" presented\n") < 4:
                time.sleep(0.1)
            time.sleep(1.5)
            shot("3-started-again")
            grounds.append(ground())
            for name, text in (("4-edited", 'theme = "mudra-light"|utc-offset = "+5:30"'), ("5-wrong", '# mine|theme = "mudra"|utc-offset = "+5:30"'),
                               ("6-put-right", '# mine|theme = "shanta-light"   # best')):
                edit(text)
                shot(name)
                grounds.append(ground())
            # ⭐ THE POINTER, which stands still in the middle of the screen through all of this.
            for name, text in (("6a-mark", '# mine|theme = "shanta-light"|pointer = "mark"'),
                               ("6b-wrong-pointer", '# mine|theme = "mudra-dark"|pointer = "hand"'),
                               ("6c-arrow", '# mine|theme = "mudra-light"|pointer = "arrow"'),
                               ("6d-mark-again", '# mine|theme = "shanta-dark"|pointer = "mark"'),
                               ("6e-taken-out", '# mine|theme = "shanta-light"   # best')):
                edit(text)
                shot(name)
            qmp.chord("ctrl", "f3")
            time.sleep(2.8)                           # and here it is written by itself
            shot("7-ctrl-f3")
            grounds.append(ground())
            port.close()
        if scenario == "sigint":
            try:
                s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
                s.connect(sig_path)
                s.sendall(b"INT\n")
                t1 = time.time()
                while time.time() - t1 < 20 and "qemu_init: powering off" not in log():
                    time.sleep(0.1)
                s.close()
                qmp.cmd("quit")
            except OSError:
                pass
        else:
            try:
                # Ctrl+Q asks, and once more does it. In `leave` the mouse has done it already, and in `super` the other key.
                for _ in range(0 if scenario in ("leave", "launcher", "super") else 2):
                    qmp.chord("ctrl", "q")
                    time.sleep(1.0)
                time.sleep(1.0)
                qmp.cmd("quit")                      # usually already powered off by it
            except OSError:
                pass
    except RuntimeError as e:
        print("  ⚠ ", e)
        return 2
    finally:
        try:
            q.wait(timeout=20)
        except subprocess.TimeoutExpired:
            q.kill()
        for p in (qmp_path, sig_path):
            if os.path.exists(p):
                os.remove(p)

    full = log()
    deltas, prev = [], 0
    for m in marks:                                  # the serial lines each step produced
        deltas.append(full[prev:m])
        prev = m
    killed = "KILLED by signal" in full

    def check(ok, what):
        print("  %s %s" % ("✅" if ok else "❌", what))
        if not ok:
            failures.append(what)

    check(not killed, "the compositor was not killed by a signal")
    if scenario == "focus":
        if not all(shots):
            check(False, "every screendump was taken (the guest died mid-run)")
        else:
            img = [read_ppm(p) for p in shots]
            start_bright = pixels_of(img[0], BRIGHT)
            check(len(start_bright) > 0 and len(pixels_of(img[0], DIM)) > 0,
                  "start: one client is told it has focus (bright), the other is not (dim)")
            still = len(start_bright & pixels_of(img[1], BRIGHT))
            check(still <= len(start_bright) // 10,
                  "Ctrl+Tab: the client that lost focus is TOLD so — its border goes dim (%d of %d still bright)"
                  % (still, len(start_bright)))
            check("focus GAINED" in deltas[2] or "focus lost" in deltas[2],
                  "Ctrl+F6: minimizing the focused window moves focus, and a client is told")
            vacated = changed(img[1], img[2])
            check(len(vacated) > 1000, "Ctrl+F6: the minimized window left the screen (%d px changed)"
                  % len(vacated))
            back = same_fraction(img[3], img[1], vacated)
            check(back >= 0.90, "Ctrl+Tab: the minimized window is BACK where it was (%.0f%% of its "
                  "pixels match the shot before it was minimized)" % (100 * back))
            first = len(start_bright & pixels_of(img[4], BRIGHT))
            check(first >= len(start_bright) * 9 // 10,
                  "Ctrl+Tab once more: back in the window that had the keys at the start (%d of %d bright)"
                  % (first, len(start_bright)))
        montage([p for p in shots if p], os.path.join(outdir, "montage.png"))
    elif scenario == "list":
        if not all(shots):
            check(False, "every screendump was taken (the guest died mid-run)")
        else:
            img = [read_ppm(p) for p in shots]
            check(list_first is not None and list_at is not None,
                  "a click on the panel gave the other client the keyboard (%s -> %s, at x = %s)"
                  % (list_first, list_second, list_at))
            # ⚠ To the window used before it, which may be the guest's: the search went over its entry.
            check(list_away != list_second, "put away with Ctrl+F6, it gave the keyboard up (%s)" % list_away)
            vacated = changed(img[1], img[2])
            check(len(vacated) > 1000, "  and its window left the screen (%d px changed)" % len(vacated))
            check(list_back == list_second, "a click on the same place brought it back (%s has the keyboard)" % list_back)
            back = same_fraction(img[3], img[1], vacated)
            check(back >= 0.90, "  where it was (%.0f%% of its pixels)" % (100 * back))
            check(list_still == list_second, "a click on the panel beside the entries changes nothing (%s)" % list_still)
        montage([p for p in shots if p], os.path.join(outdir, "montage.png"))
    elif scenario == "settings":
        flat = full.replace("\r", "")
        kept = re.findall(r"  /\.aethersafha/config\.cyml = ((?:.*\n)*?)qemu_init:", flat)
        if not all(shots) or len(shots) != 12:
            check(False, "every screendump was taken (the guest died mid-run)")
        else:
            check(len(set(grounds[i] for i in (0, 1, 3, 5))) == 4, "four themes, and the panel shows which: %s" % (grounds,))
            check(grounds[2] == grounds[1] != grounds[0], "Ctrl+F3 and quit: started again, the desktop is in that theme")
            check(len(kept) == 2 and '\ntheme = "shanta-dark"\n' in kept[0], "  which is in its settings file")
            check(grounds[4] == grounds[3], "a wrong line in the file changes nothing")
            img = [read_ppm(p) for p in shots]
            w = img[0][0]
            card = {y * w + x for y in range(62, 106) for x in range(w - 336, w - 6)}
            under = {y * w + x for y in range(112, 156) for x in range(w - 336, w - 6)}
            check(same_fraction(img[3], img[4], card) < 0.98 and same_fraction(img[3], img[4], under) < 0.98, "  and a second notice is up")
            check('There is no theme "mudra".' in flat, "  the log says why")
            check(len(set(img[5][2][3 * p:3 * p + 3] for p in under)) == 1, "put right, that notice is gone")
            check(grounds[6] not in (grounds[5], grounds[4]), "Ctrl+F3 again")
            check(len(kept) == 2 and re.fullmatch(r'# mine\ntheme = "mudra-dark"   # best\n', kept[1]) is not None,
                  "  is written into the file as it stands, comments and all: %r" % (kept[1] if len(kept) == 2 else kept))
            check('There is no pointer "hand".' in flat, "  a pointer that there is none of is named in the log")
            mid = (w // 2, img[0][1] // 2)
            for i, name, theme, what in (
                    (0, "arrow", "mudra-dark", "with no word of it the pointer is the arrow"),
                    (1, "arrow", "shanta-dark", "  Ctrl+F3: it is in the new theme's colours, and nobody moved it"),
                    (5, "arrow", "shanta-light", "  and in a light one's"),
                    (6, "mark", "shanta-light", 'pointer = "mark" while the desktop runs: the other arrow'),
                    (7, "mark", "mudra-dark", "  a wrong line changes nothing of it, and the theme in the line before it counts"),
                    (8, "arrow", "mudra-light", 'pointer = "arrow": the first one'),
                    (9, "mark", "shanta-dark", "  and the other again"),
                    (10, "arrow", "shanta-light", "  the line is taken out: the first one"),
                    (11, "arrow", "mudra-dark", "  and Ctrl+F3 once more")):
                got = pointer_at(img[i], mid[0], mid[1], theme)
                # ⛔ Its edge too: blended over itself it would be darker than one layer over the ground makes it.
                g = ground_at(img[i], *mid)
                off, seen = pointer_off(img[i], mid[0], mid[1], name, theme, g) if g else (None, 0)
                check(got == name and off == 0 and seen == 624, "%s (%s in %s, %s of %d pixels off)" % (what, got, theme, off, seen))
            check(flat.count("qemu_init: aethersafha exit 0") == 1 and not killed, "both ended with exit 0")
        montage([p for p in shots if p], os.path.join(outdir, "montage.png"))
    elif scenario == "launcher":
        flat = full.replace("\r", "")
        if not all(shots) or len(shots) != 7:
            check(False, "every screendump was taken (the guest died mid-run)")
        else:
            img = [read_ppm(p) for p in shots]
            x0 = (w - LNCH_W) // 2
            spot = {y * w + x for y in range(top, top + 260) for x in range(x0, x0 + LNCH_W)}
            check(len(found[0]) == 1 and found[1] == [], "a click on the mark in the corner: the launcher has the keyboard (%s -> %s)" % (found[0], found[1]))
            check(same_fraction(img[0], img[1], spot) < 0.6, "  and is on the screen")
            check(found[2] == found[0] and same_fraction(img[0], img[2], spot) == 1.0,
                  "a click beside it shuts it: the same client has the keyboard, and what was under it is as it was")
            check(re.search(r"launching from the launcher:\nfocus_client\n", flat) is not None and flat.count(" presented\n") == before + 1,
                  "\"focus\" and Enter start the program of that name")
            check(len(found[3]) == 1 and found[3] != found[0], "  and its window has the keyboard (%s)" % found[3])
            check(flat.count("the launcher goes to window") == 1 and len(found[4]) == 1 and found[4] != found[3],
                  "\"setu\" and a click on the second row go to that window (%s)" % found[4])
            check("from the launcher:\nNext theme\n" in flat and same_fraction(img[4], img[5], {y * w + w - 100 for y in range(2, 20)}) < 0.1,
                  "\"next th\" and Enter change the theme")
            check("from the launcher:\nQuit the desktop\n" in flat and asks, "\"exit\" and Enter ask first")
            check("qemu_init: aethersafha exit 0" in flat and not killed, "  and Enter once more quits")
            check("focus_client: window" in flat and not re.search(r"focus_client: window \d+ (key|Ctrl)", flat), "no client was sent a letter of it")
        montage([p for p in shots if p], os.path.join(outdir, "montage.png"))
    elif scenario == "leave":
        flat = full.replace("\r", "")
        if not all(shots) or len(shots) != 4:
            check(False, "every screendump was taken (the guest died mid-run)")
        else:
            img = [read_ppm(p) for p in shots]
            check(len(asked[0]) == 1, "one client has the keyboard (%s)" % asked[0])
            check(asked[1] == [], "Ctrl+Q, held for two seconds: the Leave panel has it, and every client was told so")
            check(flat.count("the Leave panel is up (Ctrl+Q)") == 1 and still_up, "  and it opened once, and quit nothing")
            box = (w // 2 - 180, PANEL_H + (h - PANEL_H) // LEAVE_TOP)
            spot = {y * w + x for y in range(box[1], box[1] + 120) for x in range(box[0], box[0] + 360)}
            check(same_fraction(img[0], img[1], spot) < 0.5, "  it is on the screen")
            check(asked[2] == asked[0], "Esc: the same client has the keyboard again (%s)" % asked[2])
            check(same_fraction(img[0], img[2], spot) == 1.0, "  and what was under the panel is as it was")
            check(asked[3] == [] and same_fraction(img[1], img[3], spot) > 0.98, "a click on \"Leave\" opens the same panel")
            check("left with the mouse, in the Leave panel" in flat and "quit on a key" not in flat,
                  "a click on its first choice quits")
            check(re.search(r"clients told to close:\n(?:[^\n]*\n)??2\n", flat) is not None, "  both clients were told to close")
            check("stopping the machine" not in flat, "  and nothing else was stopped: this is not agnos")
            check("qemu_init: aethersafha exit 0" in flat and not killed, "  the compositor exited 0")
        montage([p for p in shots if p], os.path.join(outdir, "montage.png"))
    elif scenario == "sigint":
        sent = full.find("qemu_init: sent SIGINT")
        quit_at = full.find("aethersafha: quit on SIGINT")
        check("SIGINT is read per frame" in full, "the compositor set up its SIGINT signalfd")
        check(sent >= 0 and quit_at > sent, "PID 1 sent SIGINT, and the compositor quit on it (a log line names SIGINT)")
        tail = full[quit_at:] if quit_at >= 0 else ""
        for line in ("at exit — clients told to close", "frame cost us AT EXIT", "frame loop ok"):
            check(line in tail, "the Ctrl+Q teardown ran after it: %r" % line)
        # ⚠ `exit 0` alone is not enough: a signal death prints it too (WEXITSTATUS is 0), then KILLED.
        check("qemu_init: aethersafha exit 0" in full and not killed, "a clean exit 0, not a signal death")
        blk = {}
        for line in full.splitlines():
            if line.startswith("qemu_init: ") and " SigBlk:" in line:
                who, pid, _, mask = line[len("qemu_init: "):].split()[:4]
                blk.setdefault(who, []).append(int(mask, 16))
        check(len(blk.get("compositor", [])) == 1 and blk["compositor"][0] & 2 == 2,
              "the compositor itself has SIGINT blocked (read from /proc, not from its log)")
        kids = blk.get("child", [])
        check(len(kids) >= 2 and all(m & 2 == 0 for m in kids),
              "every spawned client has SIGINT UNBLOCKED, so Ctrl+C can still stop it (%s)"
              % ", ".join("%x" % m for m in kids))
        # ⚠ The compositor's own signalfd is the detector's positive control: a scan that finds nothing
        # anywhere proves nothing about the clients.
        holds = [l.split()[1] for l in full.splitlines()
                 if l.startswith("qemu_init: ") and "HOLDS A SIGNALFD" in l]
        check("compositor" in holds, "the fd scan sees the compositor's own signalfd (the detector works)")
        check("child" not in holds, "no client inherited the compositor's signalfd")
    elif scenario == "drag":
        img = [read_ppm(p) if p else None for p in shots]
        a = bbox(img[0], BRIGHT) if img and img[0] else None
        b = bbox(img[1], BRIGHT) if len(img) > 1 and img[1] else None
        check(a is not None, "start: the focused client is on screen, told it has focus (bright)")
        want = (a[0] + DRAG_DX, a[1] + DRAG_DY, a[2] + DRAG_DX, a[3] + DRAG_DY) if a else None
        check(b is not None and b == want,
              "a titlebar drag moved the window by exactly the pointer's travel, +%d +%d (%s -> %s)"
              % (DRAG_DX, DRAG_DY, a, b))
        flat = full.replace("\r", "")
        check("drag started -- a titlebar press was caught" in flat, "the compositor caught the titlebar press")
        check("drag released -- the window stopped, frames held:" in flat, "  ...and the release ended the drag")
        check("a grip press was caught, region:\n9\n" in flat,
              "a press on the window's left edge began a LEFT resize (region 9, DECO_RESIZE_L)")
        # ⭐ JUDGED ON THE COMPOSITOR'S OWN CHROME, not the client: focus_client never re-attaches at the new
        # size, so its surface says nothing about the window's. The titlebar does — its buttons sit at the
        # RIGHT edge and its title at the LEFT, and both are in the TITLEBAR_H rows above the content.
        c = img[2] if len(img) > 2 else None
        if b and c:
            held = same_shifted(img[1], c, b[2] - 70, b[1] - TITLEBAR_H, 71, TITLEBAR_H, 0)
            moved = same_shifted(img[1], c, b[0], b[1] - TITLEBAR_H, 100, TITLEBAR_H, LEFT_DX)
            check(held >= 0.99, "the left-edge drag held the RIGHT edge: the titlebar buttons did not move "
                  "(%.0f%% unchanged)" % (100 * held))
            check(moved >= 0.99, "  ...and moved the LEFT edge with the pointer: the title is %d px further "
                  "left (%.0f%% match)" % (-LEFT_DX, 100 * moved))
        else:
            check(False, "every screendump was taken (the guest died mid-run, or the window was not found)")
        for what, name in (("left", "wide"), ("right", "wide"), ("below", "high"), ("below-left", "rise"), ("below-right", "fall")):
            check(over.get(what) == name, "over the edge %s the pointer shows which way it goes (%s)" % (what, over.get(what)))
        check(over.get("title") == "arrow" and over.get("content") == "arrow",
              "  and over the title bar and the content it is the arrow (%s, %s)" % (over.get("title"), over.get("content")))
        check(over.get("bare") == ("arrow", (0xEF, 0xEA, 0xDD), (0, 624)),
              "on the bare background of a light theme, after two seconds: the arrow, its edge blended once (%s)" % (over.get("bare"),))
        check(over.get("held") == "wide", "  with the left edge held it keeps its shape far away from it (%s)" % over.get("held"))
        d = bbox(img[3], BRIGHT) if len(img) > 3 and img[3] else None
        check(d is not None and d[:2] == (0, PANEL_H + TITLEBAR_H),
              "Ctrl+F5 with the left edge held maximized it, and the motion after that left it so (its content starts at %s)"
              % (d[:2] if d else None,))
        check("a drag or resize ended early -- its window was changed or has gone, frames held:" in flat,
              "  ...and the log says that the resize was over before the button came up")
        montage([p for p in shots if p], os.path.join(outdir, "montage.png"))
    elif scenario == "panel":
        img = [read_ppm(p) if p else None for p in shots]
        if len(img) == 4 and all(img):
            w = img[0][0]
            # The four ends of a maximized window's cross, 3 px inside its 18 x 18 button, which is 6 px off the edge.
            ends = [(PANEL_H + 6 + dy) * w + w - 24 + dx for dx in (3, 14) for dy in (3, 14)]

            def close_shows(i):
                return all(img[i][2][3 * e:3 * e + 3] == INK for e in ends)

            box = [bbox(i, BRIGHT) for i in img]
            check(box[0] is not None, "start: the focused client is on screen, told it has focus (bright)")
            check(not close_shows(0), "  ...and no cross is where a maximized window's close button goes")
            check(box[1] is not None and box[1][:2] == (0, PANEL_H + TITLEBAR_H),
                  "Ctrl+F5: its content starts below the panel and the titlebar, at (0, %d) (%s)"
                  % (PANEL_H + TITLEBAR_H, box[1]))
            check(close_shows(1), "  ...and its close button is on the screen")
            check(box[2] == box[1] and close_shows(2),
                  "a click on the panel over it, and Esc for what that opened, leave the window open (%s -> %s)" % (box[1], box[2]))
            check("the Leave panel is up (the mouse)" in full, "  the click was on \"Leave\", and opened the Leave panel")
            check(box[3] != box[2] and not close_shows(3),
                  "a click on the close button closes it (%s -> %s)" % (box[2], box[3]))
        else:
            check(False, "every screendump was taken (the guest died mid-run)")
        montage([p for p in shots if p], os.path.join(outdir, "montage.png"))
    elif scenario == "silent":
        flat = full.replace("\r", "")

        def ints_after(k, n):
            # The first `n` lines after offset k that are bare integers. ⚠ The processes share one console
            # and a compositor line is two writes (text, then newline), so a client's line can land between
            # a label and the numbers printed after it; skip anything that is not a number.
            vals = [int(s) for s in (ln.strip() for ln in flat[k:].split("\n")[1:40])
                    if s.lstrip("-").isdigit()]
            return vals[:n] if len(vals) >= n else None

        def budget_hits(line):
            # [(offset, ms)] for each disconnect of this kind at the handshake budget, in log order.
            hits, k = [], flat.find(line)
            while k >= 0:
                v = ints_after(k, 1)
                hits.append((k, v[0] if v else None))
                k = flat.find(line, k + 1)
            return hits

        sil = budget_hits(BUDGET_SILENT)
        stl = budget_hits(BUDGET_STALL)
        m = re.search(r"focus_client: window (\d+) presented", flat)
        hid = m.group(1) if m else None
        check(hid is not None and ("focus_client: window %s focus GAINED" % hid) in flat,
              "the honest client presented, and was told it has focus (window %s)" % hid)
        conn = flat.find("SILENT -- connected")
        tab = flat.find("focus cycled by TAB", conn) if conn >= 0 else -1
        check(conn >= 0 and tab > conn and (not sil or tab < sil[0][0]),
              "a Ctrl+Tab sent while the silent client was connected was handled (focus cycled by TAB, "
              "before its disconnect)")
        cm = re.search(r"SILENT -- the compositor closed the connection \(end of file\), ms after connect: (\d+)",
                       flat)
        check(len(sil) == 1 and sil[0][1] is not None and BUDGET_MS <= sil[0][1] <= BUDGET_MS + 1500
              and cm is not None and BUDGET_MS - 500 <= int(cm.group(1)) <= BUDGET_MS + 3000,
              "the silent client was disconnected at the %d ms budget (compositor: %s ms after accept; "
              "client: end of file %s ms after its connect)"
              % (BUDGET_MS, sil[0][1] if sil else None, cm.group(1) if cm else None))
        sm = re.search(r"focus_client: window (\d+) STALLED", flat)
        sid = sm.group(1) if sm else None
        # ⚠ 0.17.6: a window is put on the desktop at its client's first present, so the stalled client's never
        # was; the compositor withdraws the surface id it was given (and says which), rather than removing a window.
        rk = flat.find("withdrew the surface it never presented, id:")
        withdrawn = ints_after(rk, 1) if rk >= 0 else None
        check(len(stl) == 1 and sid is not None and withdrawn == [int(sid)]
              and ("focus_client: window %s told SETU_CLOSE" % sid) in flat
              and "STALL -- the compositor closed the connection (end of file)" in flat,
              "the stalled client was disconnected at its budget: its surface %s withdrawn, and it read "
              "SETU_CLOSE, then end of file" % sid)
        # ⭐ 0.17.6: THE HALF-MADE WINDOW NEVER REACHES THE SCREEN. It was created whole at CREATE_SURFACE, at (0,0),
        # 240x160 under a 30-row titlebar, and drawn there until its client was disconnected. Nothing else covers
        # its left strip (x < 28, below the panel, to row 190): the honest client sits at (30, 50) and the foreign
        # demo at (320, 200). So the strip must be the same with the stalled client mid-handshake (shot 1) as
        # after it was disconnected (shot 3). 0.17.6 before this fix drew the window there: the strip changed.
        if shots[0] and len(shots) >= 3 and shots[2]:
            s1, s3 = read_ppm(shots[0]), read_ppm(shots[2])
            strip = {y * s1[0] + x for y in range(PANEL_ROWS, 190) for x in range(0, 28)}
            held = same_fraction(s1, s3, strip)
            check(held >= 0.99, "the stalled client's half-made window never reached the screen: the strip it would "
                  "cover at the origin is the same mid-handshake and after it (%.0f%% of %d px)"
                  % (100 * held, len(strip)))
        else:
            check(False, "every screendump was taken (the guest died mid-run)")
        if len(shots) >= 4 and shots[2] and shots[3]:
            b3 = len(pixels_of(read_ppm(shots[2]), BRIGHT)) > 0
            b4 = len(pixels_of(read_ppm(shots[3]), BRIGHT)) > 0
            check(b3 != b4, "after both were disconnected the desktop runs on: a Ctrl+Tab moves focus, and "
                  "the honest client is told it has focus in exactly one of the last two shots (%s, %s)"
                  % ("bright" if b3 else "dim", "bright" if b4 else "dim"))
        else:
            check(False, "every screendump was taken (the guest died mid-run)")
        check("quit on a key (Ctrl+Q" in flat and "qemu_init: aethersafha exit 0" in flat and not killed,
              "Ctrl+Q twice ended it: the compositor quit and exited 0")
        montage([p for p in shots if p], os.path.join(outdir, "montage.png"))
    elif scenario == "clipboard":
        flat = full.replace("\r", "")
        a, b, c = clip
        says = re.findall(r"focus_client: window (\d+) ((?:nothing|COPIED|PASTED|could|Ctrl|key)[^\n]*)", flat)
        check(a is not None and b is not None and a != b and c == a, "the keyboard went from window %s to %s and back" % (a, b))
        want = [(a, "Ctrl+key 25"), (a, "nothing to paste"), (a, "Ctrl+key 6"), (a, "COPIED"), (a, "key 6"),
                (b, "Ctrl+key 25"), (b, "PASTED whole, from window %s" % a),
                (b, "Ctrl+key 6"), (b, "COPIED"), (b, "Ctrl+key 25"), (b, "PASTED whole, from window %s" % b),
                (a, "Ctrl+key 25"), (a, "PASTED whole, from window %s" % b)]
        for i, (w, what) in enumerate(want):
            got = says[i] if i < len(says) else ("-", "nothing")
            check(got == (w, what), "window %s: %s%s" % (w, what, "" if got == (w, what) else "   (got window %s: %s)" % got))
        check(len(says) == len(want), "and nothing else: Ctrl+Z and Ctrl+Tab reached no client")
        check("quit on a key (Ctrl+Q" in flat and "qemu_init: aethersafha exit 0" in flat and not killed,
              "Ctrl+Q twice ended it: the compositor quit and exited 0")
    elif scenario == "super":
        flat = full.replace("\r", "")
        if not all(shots) or len(shots) != 5:
            check(False, "every screendump was taken (the guest died mid-run)")
        else:
            img = [read_ppm(p) for p in shots]
            box = [bbox(i, BRIGHT) for i in img]
            check(first is not None and box[0] is not None, "start: one client has the keyboard (window %s)" % first)
            check(taps == [None, first, None, first],
                  "a tap of Super: the launcher has the keyboard; another: the client again. The left key, then the right (%s)" % taps)
            check(flat.count("aethersafha: launcher opened\n") == 2 and flat.count("aethersafha: launcher shut (a tap of Super)\n") == 2,
                  "  and the launcher opened twice and was shut twice: no chord after it was a tap")
            check(swallowed == [], "Super+C and Super+V reached no client (%s)" % swallowed)
            check(box[1] is not None and box[1][:2] == (0, PANEL_H + TITLEBAR_H),
                  "Super+Up: its content starts at (0, %d), below the panel and the title bar (%s)" % (PANEL_H + TITLEBAR_H, box[1]))
            check(box[1] != box[0] and box[2] == box[0], "Super+Up again: back where it was (%s -> %s)" % (box[1], box[2]))
            gone = changed(img[2], img[3])
            check(away != first and len(gone) > 1000,
                  "Super+H: window %s has the keyboard no more, and it left the screen (%d px changed)" % (first, len(gone)))
            there = same_fraction(img[4], img[2], gone)
            check(back == first and 1 <= tabs <= 4 and there >= 0.90,
                  "Super+Tab, %d times: it is back with the keyboard, where it was (%.0f%% of its pixels)" % (tabs, 100 * there))
            check(typed_c == [(first, "key 6")], "a C without Super is its own, and the one key that a client got (%s)" % typed_c)
            check(in_leave == [None, None] and still_up and flat.count("the Leave panel is up (Ctrl+Q)") == 1,
                  "Super+Q asks, and a tap of Super changes nothing in the Leave panel (%s)" % in_leave)
            check("quit on a key (Ctrl+Q" in flat and "qemu_init: aethersafha exit 0" in flat and not killed,
                  "Super+Q once more ended it: the compositor quit and exited 0")
            check(flat.count("quit on a key") == 1 and "left on a key" not in flat, "  and the log says so once")
        montage([p for p in shots if p], os.path.join(outdir, "montage.png"))
    elif scenario == "chords":
        flat = full.replace("\r", "")
        if not all(shots) or len(shots) != 9:
            check(False, "every screendump was taken (the guest died mid-run)")
        else:
            img = [read_ppm(p) for p in shots]
            font = read_font("lib/kashi_font_data.cyr")
            bar = (TITLEBAR_H - 16) // 2 - TITLEBAR_H          # a title bar's text, from its window's content
            check(had == [True, True] and asks is not None and can == 7,
                  "the client that asks (window %s) is told what the desktop can, %s: the chords, a title and a pointer" % (asks, can))
            want = [(15, 3), (15, 2), (7, 3), (7, 2), (26, 3), (26, 2), (23, 7), (23, 6), (6, 1), (6, 0)]
            check(keys_it == want, "it heard Ctrl+L, Ctrl+D, Ctrl+W, Ctrl+Shift+T and a bare C, down and up, each with what "
                  "is held, and neither Super+X nor Ctrl+F5 (%s)" % keys_it)
            check("window %s heard 225 with 7" % asks in flat, "  and Shift's own press beside Ctrl says both")
            told = ["heard 4 with 1", "heard 227 with 17", "heard 227 with 0", "focus lost", "focus GAINED"]
            good = sum(1 for t in at_once if t == told)
            check(good == 5, "with A held and let go while the launcher opens and shuts within one frame it hears that the keyboard "
                  "was away, %d times of 5 (%s)" % (good, next((t for t in at_once if t != told), told)))
            big = bbox(img[2], BRIGHT)
            check(big is not None and big[:2] == (0, PANEL_H + TITLEBAR_H) and at[:2] != big[:2],
                  "Ctrl+F5 maximized it all the same: its content starts at (0, %d) (%s)" % (PANEL_H + TITLEBAR_H, big))
            # Its name on this target is the protocol's, and a number if the other one opened first.
            name = next((n for n in ("setu-surface", "setu-surface 2")
                         if find_text(img[1], font, n + ": Example Domain", at[1] + bar) is not None), None)
            x = find_text(img[1], font, "%s: Example Domain" % name, at[1] + bar) if name else None
            check(x == at[0] + TITLE_X, "its title bar reads '%s: Example Domain' (column %s)" % (name, x))
            check(find_text(img[2], font, "%s: Example Domain" % name, PANEL_H + (TITLEBAR_H - 16) // 2) == TITLE_X,
                  "  also when it is maximized")
            on_list = lambda i, t: find_text(i, font, t, (PANEL_H - 16) // 2, LIST_X, 1) if name else None
            x = on_list(img[8], ("%s: ]0;x puka (gone)" % name)[:23])      # an entry has 24 cells: 23 of a longer text, and '…'
            check(x is not None, "where the panel has room, its list says that too, behind the name and cut: '%s…' (column %s)"
                  % (("%s: ]0;x puka (gone)" % name)[:23], x))
            x = (on_list(img[4], name), on_list(img[5], name))
            check(x[0] is not None and x[0] == x[1], "another title moved nothing there: the name stands in the same column (%s, %s)" % x)
            x = find_text(img[5], font, "%s: ]0;x puka (gone)" % name, at[1] + bar) if name else None
            check(x == at[0] + TITLE_X, "the title that is up to no good is plain text behind the desktop's name for it: "
                  "'%s: ]0;x puka (gone)' (column %s)" % (name, x))
            check("has another title" in flat and "puka (gone)" not in flat and "]0;x" not in full and "\u202e" not in full,
                  "  and no line of the log holds it, raw or otherwise")
            check(pointer_at(img[3], at[0] + 200, at[1] + 80) == "hand", "over its content the pointer is a hand (%s)"
                  % pointer_at(img[3], at[0] + 200, at[1] + 80))
            check(pointer_at(img[4], at[0] + 200, at[1] - 15) == "arrow", "  and over its title bar the arrow (%s)"
                  % pointer_at(img[4], at[0] + 200, at[1] - 15))
            hidden = {(at[1] + 80 + j) * img[5][0] + at[0] + 200 + i for i in range(-12, 17) for j in range(-12, 25)}
            bare = img[5][2][3 * (min(hidden)):][:3]
            check(all(img[5][2][3 * i:3 * i + 3] == bare for i in hidden), "  hidden, there is none over its content")
            check(pointer_at(img[6], at[0] + 200, at[1] - 15) == "arrow", "  and still the arrow over its title bar (%s)"
                  % pointer_at(img[6], at[0] + 200, at[1] - 15))
            check(keys_other == ["Ctrl+key 6", "key 6"],
                  "the other client (window %s), which asked for the clipboard alone, gets Ctrl+C and no Ctrl+L (%s)" % (other, keys_other))
            check("quit on a key (Ctrl+Q" in flat and "qemu_init: aethersafha exit 0" in flat and not killed,
                  "Ctrl+Q twice ended it: the compositor quit and exited 0")
        montage([p for p in shots if p], os.path.join(outdir, "montage.png"))
    elif scenario == "gone":
        flat = full.replace("\r", "")
        check("LEAVING" not in deltas[0], "the first shot was taken with both clients still there")
        check("LEFT -- exiting" in flat and "hung up -- its window stays, without a connection" in flat,
              "one client presented its last frame and exited, and the compositor kept its window")
        check(flat.count("a program has ended: leave_client -- Exit 0: it reported no error.") == 1,
              "  ...and waited for its program, which ended with 0")
        img = [read_ppm(p) if p else None for p in shots]
        dead = bbox(img[1], ORANGE) if len(img) > 1 and img[1] else None
        live = bbox(img[1], BRIGHT) or bbox(img[1], DIM) if dead else None
        check(dead is not None, "the window still shows the last frame its client presented before it left (%s)"
              % (dead,))
        if dead and live and img[0]:
            # "setu-surface" is 12 cells and the box holds 17: "setu-surf", the ellipsis, a space, "(gone)".
            was, now = title_cells(img[0], dead[0], dead[1], 18), title_cells(img[1], dead[0], dead[1], 18)
            l0, l1 = title_cells(img[0], live[0], live[1], 18), title_cells(img[1], live[0], live[1], 18)
            # The one that opened second is "setu-surface 2": two windows of one title are told apart (0.19.3).
            one, two = (was, l0) if not any(was[12:]) else (l0, was)
            check(all(one[:12]) and not any(one[12:]) and two[:12] == one[:12] and not two[12] and two[13]
                  and not any(two[14:]),
                  "while both were live their title bars read the same 12 characters, and one has a number after them")
            check(now[:9] == was[:9] and now[9] != was[9] and not now[10] and all(now[11:17]) and not now[17]
                  and now[15] == was[1],
                  "its client gone, the title is cut after 9 characters and 6 more follow the gap, the fifth of them "
                  "the title's own 'e': (gone)")
            check(l1 == l0, "the live window's title has not changed by a pixel")
            strip = {y * img[0][0] + x for y in range(live[1] - TITLEBAR_H, live[1]) for x in range(live[0], live[0] + 240)}
            same = same_fraction(img[0], img[1], strip)
            check(same == 1.0, "  ...nor has the rest of its title bar (%.1f%% the same)" % (100 * same))
        else:
            check(False, "both windows were found in both screendumps")
        check("quit on a key (Ctrl+Q" in flat and "qemu_init: aethersafha exit 0" in flat and not killed,
              "Ctrl+Q twice ended it: the compositor quit and exited 0")
        montage([p for p in shots if p], os.path.join(outdir, "montage.png"))
    else:
        check("HOSTILE attach" in full, "the hostile client ran (stride 4 on a 240-wide surface)")
        check("surface refused" in full, "the compositor refused its surface")
        check(bool(shots and shots[0]) and len(pixels_of(read_ppm(shots[0]), BRIGHT)) > 0,
              "the desktop runs on, with the honest client told it has focus")
    print("  --- serial (clients and verdict lines) ---")
    for line in full.splitlines():
        if any(k in line for k in ("focus_client", "presented surface", "surface refused",
                                   "qemu_init: aethersafha", "KILLED", "SIGINT", "SigBlk", "SIGNALFD",
                                   "drag started", "drag released", "resize started", "ended early", "has ended", "pointer ",
                                   "accepted client", "client connected", "focus cycled", "quit on", "launcher opened", "launcher shut")):
            print("    " + line.rstrip())
    print("  %s %s (screendumps and montage in %s)" % (
        "PASS" if not failures else "FAIL", scenario, outdir))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
