# 001 — What a setu client can count on from aethersafha

> **As of 0.20.0**, which is built on setu 0.13.0, read against agnos 1.58.3 and run on 1.59.2, with cyrius 6.7.24. Written because a client could not find
> this out anywhere but the source: thoth asked for it while planning its AGNOS window ([`../development/issues/archived/2026-09-17-a-setu-client-outside-the-registry-cannot-start.md`](../development/issues/archived/2026-09-17-a-setu-client-outside-the-registry-cannot-start.md)).
> Every row names the code that makes it true. **Where this page and the code disagree, the code is right and this
> page is the bug.** The wire itself is setu's (`setu/src/proto.cyr`); this page is what the compositor does with it.

## 1. How a client is started

**On agnos a client does not dial.** The compositor mints a `#97` channel, endows one end to the child, and spawns
it with `#43` in the line form. The child finds its end in `AGNOS_CHAN`; `setu_connect` refuses without it (−9).
`ae_client_spawn` in `src/main.cyr` is the one writer of that sequence.

| way | what it does | where |
|---|---|---|
| **The launcher** | **Ctrl+F2**, **a tap of Super** or a click on the mark in the corner opens it; typing narrows it, Up / Down / the wheel move, Enter or a click does the row, Esc, another tap of Super or a click beside it goes back. Its programs, in order: `puka` (`/bin/puka`), `crab` (`/bin/crab`), then `thoth` (`/bin/thoth gui`), `abacus` (`/bin/abacus`), `jalwa` (`/bin/jalwa gui`), `doom` (`/bin/doom`) and `settle` (`/bin/settle`), each **only when its file in `/bin` exists** (`doom` needs `/DOOM1.WAD` as well), then every other program that has **a `.desktop` file in `/usr/share/applications`**, by that file's name | the `lnch_register` block in `main()`; `prg_scan`, `src/programs.cyr` |
| **`--spawn NAME`** (repeatable) | starts a registered app at boot, by its launcher name. No exit verdict — the desktop runs normally. An unknown name is logged and nothing starts | same block; `lnch_find` |
| **`--clients`** | pre-spawns puka and crab and runs a bounded probe with an exit verdict. For harnesses; its shape is fixed | same block |

- **A program is added by its own file, and not here** ([`../guides/a-program-in-the-launcher.md`](../guides/a-program-in-the-launcher.md)). It is read when
  the launcher opens. The rows above stand first and keep their order, because QEMU harnesses select by row.
- The line form is `#43`'s: `PATH arg arg`, split on spaces, **no quoting**, at most 127 bytes and 16 tokens.
- **Linux** is a different target, not a fallback: the compositor listens on an AF_UNIX `SOCK_SEQPACKET` socket
  and a client connects. `--client PATH` spawns one with `SETU_SOCKET=<socket>`, `HOME` and `PWD` as its entire environment (the last two as in §2), and puts it into the launcher. No `.desktop` file is read there.

**Where its window goes** is the desktop's to say: where the last window of its name was, else the next free step of the cascade, always
whole on the screen where it fits (`plc_put`, `src/places.cyr`). The name is the launcher's, and a number for a second one, "puka 2".

## 2. The environment a spawned client gets (agnos)

A parent-supplied env blob **replaces** the kernel's default (`HOME=/`, and `PWD` as the child's working directory); it
does not merge with it (agnos ABI §4.6). So the client gets exactly these three — `lnch_env_pack` in `src/launcher.cyr`:

| variable | value |
|---|---|
| `AGNOS_CHAN` | the endowed channel fd |
| `HOME` | the compositor's own `HOME`; **`/`** if that is unset, empty, or over 255 bytes |
| `PWD` | the compositor's own `PWD`, same rule |

**The client's working directory** is that `PWD` when it is an absolute path to a directory that exists, else the
compositor's own (agnos 1.57.18 and later; before it no process had one, and `PWD` was only a variable). Nothing else is
passed.

## 3. Keys

**Delivery.** `SETU_INPUT_KEY(id, usage, state)`, to the **focused** window's client only. `usage` is a USB HID
Keyboard/Keypad-page (0x07) usage. Which events a window gets, and what `state` says, is settled by the flags of its
CREATE_SURFACE (`setu_srv_forward_key_held`, `src/setu_dispatch.cyr`):

| flag | events | `state` |
|---|---|---|
| none of these | presses only | 0 |
| `SETU_SURF_FULL_KEYS` (`1`) | presses and releases | `SETU_KEY_DOWN` (`1`) for a press, 0 for a release |
| that and `SETU_SURF_CLIPBOARD` (`4`, §3a) | the same, and Ctrl with C, X, V and A | the same, and `SETU_KEY_CTRL` (`2`) beside it on those four keys |
| `SETU_SURF_CHORDS` (`16`) | the same, and **every key with Ctrl that the desktop does not claim** | the same, and **with every event what is held**: `SETU_KEY_CTRL` (`2`), `SETU_KEY_SHIFT` (`4`), `SETU_KEY_ALT` (`8`), `SETU_KEY_SUPER` (`16`) |

`SETU_SURF_CHORDS` brings the releases with it, whether `SETU_SURF_FULL_KEYS` is set or not. ⛔ Test the bits and never the word for `1`. A window gets
nothing of a flag that it did not set.

`SETU_INPUT_FOCUS(id, 1)` says that a window has the keys and `(id, 0)` that it has not, also when it is the launcher or the
Leave panel that has them. Without them a program shows no caret and no accent, and lets go of every key it holds: the releases go elsewhere. It is told in the order in which it
happened, between two keys: a launcher that opens and shuts within one frame is a `0` and a `1` (since 0.20.0; before it nobody was told).

**Claimed by the compositor — never delivered.** Every chrome key is a **chord with Ctrl or Super**, whichever is
held, or both (the table is `src/acts.cyr`). Through 0.19.9 it was Ctrl alone:

| Ctrl or Super with | does |
|---|---|
| Q | ask what to do: quit the desktop, and on agnos restart the machine or power off. Once more: quit |
| Tab | focus the window used before this one; again with Ctrl or Super held, the one before that |
| F2 | open the launcher; once more, start it over |
| F3 | cycle the desktop theme |
| F4 · F5 · F6 | close · maximize · minimize the focused window |
| F7 … F10 | move the focused window ← → ↑ ↓ |
| Up, with Super alone | maximize the focused window; once more, back to what it was |
| H, with Super alone | minimize the focused window |
| **a tap of Super**, pressed and let go with nothing between | open the launcher; once more, shut it. In the Leave panel it does nothing |
| **any other key pressed while Super is held**, with Ctrl or without | **nobody's**, press and release, whatever a window asked for |
| **any other key pressed while Ctrl is held** | **the window's, if it asked** (below). Else nobody's: it is not told that Ctrl is held, so a forwarded Ctrl+R would be a bare R to it |
| every key, press and release, while the launcher or the Leave panel is open | the panel's own. So is every button press and the wheel; the release of a button that was down before still reaches its client |

**Keys with Ctrl, for a window that asks.** Ctrl, and neither Super key beside it. Shift and Alt may be held as well, and the word
says so (`route_chord_is_windows`, `src/route.cyr`).

- With `SETU_SURF_CHORDS` (`setu_client_request_chords`; `CYL_CHORDS` in cylander) it is every key but the eleven of the table's first six
  rows: Q, Tab and F2 to F10. Ctrl+Up and Ctrl+H are the window's: the desktop has those with Super alone. A desktop that gives them says
  `SETU_CAP_CHORDS` (§3b); an older one passes the flag over, and there no such key comes.
- With `SETU_SURF_CLIPBOARD` alone it is C, X, V and A (§3a).
- ⚠ They reach a program, and what it makes of them is its own. puka on agnos refuses Ctrl+C, D, Z and L still: agnos has no signal from a
  key, and no end of file on a channel short of closing it.

**Delivered bare: everything else** — Esc, Tab, F1–F12, arrows, Enter, letters, digits.

**Modifiers.** The eight modifier usages `0xE0`–`0xE7` (LCtrl LShift LAlt LGui RCtrl RShift RAlt RGui) are
delivered as ordinary key events, Ctrl's and Super's (Gui) own included. A FULL_KEYS client can track Shift, Alt and
Super from those edges; a press-only client sees only their presses. **Alt is never claimed**: Alt+X arrives as an Alt
press, then an X. On agnos RCtrl arrives as `0xE0`, like LCtrl.

**With the chords every event says what is held, and that counts more than the edges.** It is the state after the event, also on a
modifier key's own: Shift's press says Shift, its release does not, unless the other one is still down. A window that got the keyboard while
Shift was held never saw it go down, and on agnos a full channel can lose an edge; the next key says how it is. Left and right are not told
apart, and Caps Lock is not in it. `SETU_KEY_SUPER` is only ever seen on a modifier key's own event and on the release of a key that was down
before: no key that goes down with Super is delivered.

**Super on agnos is new.** The kernel has sent it since agnos 1.59.2, and bhumi 1.5.3 reads it. On an older kernel, or under a
desktop built on an older bhumi, no client ever gets `0xE3` or `0xE7` and Super does nothing. ⚠ So a client can now get two
usages there that it never had; pass over a key you have no use for.

**What a tap of Super looks like from a window.** The one that opens the launcher: a press, a release, then
`SETU_INPUT_FOCUS(id, 0)`. The one that shuts it: neither of the two, only `SETU_INPUT_FOCUS(id, 1)`.

**Releases.** A release is a window's when the press was, also while Ctrl or Super is held by then (since 0.19.9). While one of them is held, a key whose press
reached nobody has a release that reaches nobody. ⚠ **Two boundaries.** Release Ctrl or Super *before* the chorded key and that key's **release** is
forwarded bare, so a client that gets releases sees one with no press. And a release goes to the window that has the keyboard **then**: where
the focus moved while a key was down, the new window gets a release with no press, and the old one was told by `SETU_INPUT_FOCUS(id, 0)`
to let go. Every client shipped treats a stray release as a no-op.

**Stability.** The claimed set changed three times: 0.16.25 put the window keys on Ctrl, 0.16.26 moved F2 and F3, and
0.20.0 gave Super what Ctrl has. ⛔ **With that one a key pressed while Super is held reaches no client**; it had
arrived as a bare key. Any further change will be marked ⛔ in `CHANGELOG.md`. What clients get because they asked is no change of it: four
chords with the clipboard (0.18.6), and the rest with `SETU_SURF_CHORDS` (0.20.0).

**Pointer, briefly.** `SETU_INPUT_PTR_BTN` numbers buttons **1 = left, 2 = right, 3 = middle** — the kernel's bit
order plus one, **not X11**. The wheel is its own kind (`SETU_INPUT_PTR_SCROLL`, 12). Focus, decorations and drags
are left-button only; the other buttons are forwarded and do nothing else.

## 3a. The clipboard (0.18.6)

A client that was created with `SETU_SURF_CLIPBOARD` (CREATE_SURFACE flag `4`, setu 0.10.0; `setu_client_request_clipboard`
sets it and `SETU_SURF_FULL_KEYS`) has a clipboard. **Use [takhti](https://github.com/MacCracken/takhti)** for it, which has
the client's end and the one used here (`setu_clip_*`, `src/setu_dispatch.cyr`).

A client that was created with `SETU_SURF_THEME` (CREATE_SURFACE flag `8`, setu 0.11.0; `setu_client_request_theme`) is told which
theme the desktop shows, by its name in rupa: once ahead of the `SURFACE_CREATED` that answers it, and again at every change. One that makes
its surface with `setu_client_open`, before it draws, has its first frame in that theme. The name may be one it does not know, and
then its own colours are the better choice than none.

- **Its four keys.** Ctrl, and Ctrl alone, with C, X, V and A is delivered to it, press and release, with `SETU_KEY_CTRL` (`2`) beside
  `SETU_KEY_DOWN` (`1`) in `state`: `3` is pressed, `2` let go. Every other chord is nobody's unless it asked for those too
  (`win_takes_chord`, `src/window.cyr`; §3).
- **It is told what there is** by a `SETU_CLIP_OFFER` whenever it gets the keyboard, and at every change while it has it. A
  client that never hears one is on an older desktop, and there is no clipboard.
- **Only the window with the keyboard** may copy or ask. From any other the messages are passed over without an answer. ⚠ A
  new window takes the keyboard at its first present (roadmap I1), so this is no wall against a program that is up to
  no good, only against one in the background.
- **The desktop keeps the text**, UTF-8 of at most 65,536 bytes, after its client has gone. A client that ends right after a
  copy calls `takhti_finish` first.
- Without the flag nothing is sent, and the three messages are passed over. It is no reason to disconnect a client.

## 3b. What this desktop can, a title, and the pointer (0.20.0)

**Ask first.** A client that was created with `SETU_SURF_CAPS` (CREATE_SURFACE flag `32`; `setu_client_request_caps`) is sent one
`SETU_CAPS(id, can)` ahead of the `SURFACE_CREATED` that answers it, beside a `SETU_THEME` if it asked for that, in either order.
`can` is `SETU_CAP_CHORDS` (`1`) | `SETU_CAP_TITLE` (`2`) | `SETU_CAP_CURSOR` (`4`), all three here (`ae_can`, `src/setu_dispatch.cyr`).
⛔ A desktop without them passes the flag over and says nothing, and that is the answer. Send it neither of the two records below: each costs a
frame there. setu's client does this by itself. **No client that did not ask is ever sent `SETU_CAPS`.**

**A title.** `SETU_TITLE`, in pieces of 32 bytes (`setu_client_set_title`; `cyl_set_title` in cylander), at any time from `SURFACE_CREATED` on. Sent
ahead of the first ATTACH the window opens with it. It is on the screen in the frame that reads its last piece.

- ⛔ **It never stands alone.** The title bar reads `<name>: <title>`: "voyager: Example Domain", "puka 2: make". The name is the desktop's, the
  launcher's on agnos and `setu-surface` on Linux, with its number, and the name is never cut for a title: where there is not enough room the title is, and with fewer than three cells for it there is none. So leave your own
  name out of it. A title that is only that name, in whatever capitals, says nothing.
- **It is made into one line.** At most 128 bytes, up to the first 0. Control characters, line ends and spaces of every width become one blank, none
  of them at an end. The marks of direction, whatever nobody can see (joiners, fillers, U+FE0F, U+00AD) and an accent that is a character of its own
  are left out. Bytes that are no UTF-8, and characters that the desktop's font does not have, are drawn as `�` (`win_said_clean`,
  `src/window.cyr`; `rend_said_into`, `src/render.cyr`).
- **The panel's list has it too,** behind the same name, where there is room for three cells of it. From its first title on an entry keeps a width of 24 cells,
  whatever it says then, so that no title moves another entry.
- **Nothing else has it.** The launcher, the Leave panel, the places, the accessibility tree and the log go by the name.
- **It goes with its client.** A window that stays reads `<name> (gone)`, as if nothing had been said.
- ⚠ On agnos a full channel drops the oldest record, so a piece can be missing. Then the title before it stays; half of one is never shown. setu's
  client sends title and pointer once more whenever its window gets the keyboard.

**The pointer.** `SETU_CURSOR(id, shape)` (`setu_client_set_cursor`, `cyl_set_cursor`): the arrow `0`, the text cursor `1`, the hand `2`, none `3`; any other
number is the arrow (`route_cursor`, `src/route.cyr`).

- **It counts over the window's own content and nowhere else.** Over the title bar, the panel, another window, while the launcher or the
  Leave panel is open, and while a window is moved, it is the arrow.
- **The outermost 6 px of the window on the left, on the right and below are the desktop's** (`RESIZE_M`), though they lie over the content: a press there
  sizes the window and never reaches the client. Since 0.21.0 the pointer shows that there, left and right, up and down or aslant, and keeps the shape
  while the edge is held. ⛔ These shapes have no number here. A client that asks for 4 or more gets the arrow.
- **Which arrow it is, and its colours, are the person's** (since 0.21.0): the arrow chosen in the settings, in the colours of the theme, and the text cursor and the
  hand in those colours too. A client is told of neither.
- With the left button held since a press on the content the shape goes along wherever the pointer goes, but for none: hidden it is over the
  content alone.
- It ends with its client, so one that crashed with the pointer hidden gives it back.

**Only for its own window.** Either record with another window's id changes nothing, like one that comes before there is a window, after it was closed by hand, or with
a length or a place that cannot be. None of that is an error (§5).

## Pointer

- **PTR_BTN and PTR_SCROLL carry no position,** so a client reads the position from the PTR_MOVE before them. The
  compositor sends one first whenever the window or the point changed since the last it told that client.
- **The panel's rows belong to no client** (since 0.18.4). A press, a motion or a wheel step there is sent to nobody.
- **A release goes to the window that got the press,** with its point clamped into that window's content, even if the
  pointer has left it. A client whose press went elsewhere gets no release.
- **A point lies in the window's content, not in the buffer.** Beside a buffer that is smaller (§4) the window is the client's
  all the same, and a point there is past the buffer's last column or row. Check before you use it as an index.

## 4. The largest surface a client may attach

A client's pixels live in a kernel shared-memory slot the **client** creates. setu's `setu_client_present` tries
`#86` first and falls back to `#71`:

| slot | when | bytes per slot | BGRA pixels | examples |
|---|---|---|---|---|
| `#86 shm_create_gpu` | a GPU carve-out exists (AMD hardware) | **32 MB** (`GPU_SHM_SLOT_SIZE`, agnos `kernel/core/gpu_regs.cyr`) | 8,388,608 | 3840×2160 fits |
| `#71 shm_create` | no carve-out — **QEMU**, or `#86` refused | **2 MB** (one 2 MB page) | 524,288 | 1024×512 and 960×540 fit; **960×600 does not** |

- **16 slots system-wide** (`SHM_MAX`), shared by every client. A resize holds two for one present (setu 0.8.11).
- **Over the cap**, the create fails and `setu_client_present` returns **−45** with nothing sent (setu ≥ 0.8.11), so a
  client can retry smaller.
- **On Linux, build with setu ≥ 0.9.2 if your window can be resized.** It keeps a replaced buffer until the compositor has
  taken every record sent. Through 0.9.1 the buffer went at once, a COMMIT still waiting named a file that was gone, and that
  disconnects the client (§ 5): dragging a window's edge could end it. At most 32 replaced buffers wait, and past that a new
  size answers **−45** too. There the same size works once the compositor has caught up.
- **The compositor refuses an ATTACH past 32 MiB** (`SURF_MAX_BYTES`), the same as `#86`'s slot, so a 3840×2160 client
  survives its own maximize. § 5 says what a refused ATTACH costs the client.
- The compositor sends **no initial `SETU_CONFIGURE`** stating a cap. It sends `SETU_CONFIGURE(id, w, h, state)` when
  it resizes a window (maximize, a grip drag); a client that cannot allocate the new size keeps presenting its old one.
  `state` says whether the window is maximized. One that a grip has sized is not, also if it was before.
  Maximized, that is the screen's width and its height less 56: the panel's 26 rows and the title bar's 30 (since 0.18.4;
  before, less 30).
- **A buffer need not have its window's size.** What was attached last is shown at its own size from the top left corner of the
  content, and no more of it than the window holds. Beside a smaller one the desktop's body colour shows. Every window that was
  enlarged looks so until its client answers the CONFIGURE, and that of a client that keeps its size does for good. Both kinds
  of frame draw the same (`win_surf_w` / `win_surf_h`, `src/window.cyr`).
- **Which size costs the desktop its GPU.** A smaller buffer does not, and neither does one that is only higher than its window.
  One that is **wider** than its window does, as does one whose rows are padded (a stride above 4 bytes a pixel): the kernel's
  copy knows no stride, so every window is drawn on the CPU while such a one is on the screen. The compositor through 0.19.8 did
  that for a smaller buffer as well.
- ⚠ **On agnos, a buffer that is freed too early costs a frame.** On a GPU frame the kernel copies a window's buffer every time,
  and the compositor learns of the next buffer where it reads the COMMIT, once a frame. setu through 0.12.0 frees the old one right
  behind that COMMIT. With the client on another CPU that can fall between the two: the kernel refuses the copy, and the window
  shows its body colour for that frame, without its content. So a client built on such a setu can blink while it is enlarged.
  Nobody is disconnected for it. The log has `a client's slot was refused` once a run, and the exit report has the number.

## 5. What ends a client

- **Any error disconnects a client at once, on Linux** (`ae_client_serve`, `src/setu_clients.cyr`). The errors:
  - a record that is wrong where it comes (but never a title, a pointer or one of the clipboard's: §3a, §3b);
  - a CREATE_SURFACE or an ATTACH the size check refuses, or an ATTACH that names no buffer;
  - a COMMIT whose buffer cannot be read, because it is gone, too short or not a regular file (but a COMMIT of the buffer
    the window already shows, at the same size and stride, reads nothing and is no error: the window keeps its pixels);
  - no room for the window: all 16 are live (below), or no memory;
  - a SURFACE_CREATED that cannot be sent.

  A client that was given a surface id and has not presented gets SETU_CLOSE first; one that has presented gets end of
  file, and its window stays, marked `(gone)`.
- **On agnos such an error is counted, by the frame.** A frame stops reading a client at its first error, and counts one
  whatever good records came before it. Only a frame that takes records without an error starts the count again. At 200 the
  client is disconnected as on Linux: its channel is closed, so its reads and sends say that the peer has gone, and its window
  stays, marked `(gone)`, however the program ends then.
- **An end of file is final at once,** on both, whether the client has presented or not.
- **The handshake budget** is 10 s from accept to the first COMMIT, on Linux. agnos has none.
- **The close budget** is 2 s, on both: a client that ignores SETU_CLOSE gets end of file 2 s after its window leaves
  the desktop. On agnos its program runs on for as long as it likes, and the desktop does not end it. While somebody restarts
  the machine or powers it off, the desktop waits for such programs too, for 10 s at most, and the Leave panel counts them before
  that.
- **Eight clients at once.** On Linux a ninth connection is accepted and closed, and so is one the compositor cannot
  allocate handshake state for. On agnos a ninth program is not started, and a notice says so. One that has gone makes room.
- **A client that hangs up keeps its window,** showing its last pixels on a CPU frame and the theme fill on a GPU
  frame, until the operator closes it or a new client needs the room. Its title bar says **`(gone)`**. On agnos the window goes
  by itself where the program ended with 0 (next section).
- **At most 16 client windows.** The 17th evicts the window whose client went first, silently. CREATE_SURFACE is
  refused with **−9** only when all 16 are live.

## 6. Leaving

**When the window goes by itself.** In two cases, and in no other:

1. **The client sends `SETU_CLOSE` for its own surface.** The window goes in the frame that reads it, on both targets, and the
   connection is closed. The program may run on: to save, for instance. ⚠ The compositor through 0.19.8 took that record for an
   error. On Linux the window then stays, marked, as after an end of file, and on agnos nothing comes of it.
2. **On agnos, the program ends with 0** and hung up by itself, by exiting or by closing its connection. The desktop started it,
   so it asks the kernel how it ended (`ae_programs_ended`, `src/ended.cyr`). On Linux it does not know which program a connection
   belongs to.

**So on agnos a client may just exit, and the code counts.** With 0 its window goes. With any other code, a fault or a signal the
window stays, marked, and a notice says how the program ended, until the window goes. A program that ended before it had a window
gets a notice of 30 s, whatever its code; so does one that closed its window itself and then ended badly. ⚠ There is one notice:
the next program that has something to say takes its place, and so does a launch that is refused. The first one's window then
stands there without one, and what it said is in the log. Nothing is said of one whose window the operator had closed. Return
something else than 0 only when something went wrong.

**The mark.** Once the compositor reads the end of file the title bar of a window that stays reads
`<title> (gone)`. That is in its next frame, or in the one after if the client had only just made its first present or, on
Linux, left input unread; records still waiting are read first (below). The title is cut to make room for the mark, and a
window too narrow for both shows `(gone)`, or `gone` (`rend_gone_caption`, `src/render.cyr`; 0.18.3). Below 108 px, which
only a client can ask for, the word is cut where the buttons begin. A client does not have to draw the mark itself.

**A client that wants its last frame to stay** has to end otherwise than with 0 on agnos, and to let the compositor read the
frame:

> After the last COMMIT, keep the connection open and the buffer in place, and go on reading the connection, until
> SETU_CLOSE, end of file, or **1 second** has passed. Then exit.

- **When a commit is read.** Once a frame the compositor takes each client's records, then draws. A buffer it has not seen
  is copied as the records are taken; one the window already shows is read as the window is drawn. So a commit has been read
  by the end of the first whole frame after it, which is at most two frame times, unless one of these puts it off:
  - **A client's first present ends the take.** A commit sent right behind it is read one frame later.
  - **A frame takes at most 64 records from a client,** which is 32 presents. An agnos channel holds no more. A Linux socket
    does: 278 were measured, and those take five whole frames. An end of file behind them waits as long.
- **Nothing says that it was read.** The compositor sends SURFACE_CREATED, CONFIGURE, CLOSE and input, and no
  acknowledgement.
- **Nothing bounds a frame in time,** only its work: 64 records and one buffer of at most 32 MiB for each client, and 16
  client windows. The longest measured is 170 ms, one 2048×2048 window on a CPU frame in QEMU; AMD hardware took 64 to 150 ms.
  Three of the longest are 510 ms, and a second covers three frames of up to 333 ms.
- **On Linux, a client that presents faster than the desktop draws waits 2 seconds.** With a full socket its last commit can
  take seven frame times, which is 1.2 s at 170 ms.
- **The connection counts, not only the buffer.** An end of file read together with the last COMMIT discards it, and the
  window keeps the frame before (`setu_srv_handshake_drain`). This is so on Linux too, where the buffer is a file in
  `/dev/shm` that outlives a crash and goes when `setu_client_close` unlinks it. On agnos the kernel frees the buffer as
  the process exits.
- **`SETU_CLOSE` is the other wish.** It takes the window away, and a COMMIT read together with it is discarded. ⚠ For its own
  surface only: one that names another is an error like any wrong record (§ 5).
- **A first present needs the wait most.** If the buffer is gone before it is read, no window appears at all.
- **Two windows the wait does not help.** On a GPU frame nothing is copied, so once the client is gone the body is the theme
  fill. A minimized window is not drawn, so a buffer it already shows is not read until it is restored.

## Not the compositor's (recorded so the picture is whole)

- **A channel fd can be waited on.** From agnos 1.57.18 `epoll_wait` watches `#97` channel ends: one is readable when a
  record is queued or its other end has gone. The stdlib's `fd_wait_ready(fd, 0, timeout_ms)` waits that way from cyrius
  6.7.22, and on Linux it already waited on the socket: 1 ready, 0 the time passed. On an older agnos kernel it answers −38,
  and there a client polls and calls `sys_pause`.
- setu has no protocol version on the wire. A client asks what the desktop can instead (§3b), and a kind that an older end does not know is never sent
  to it. Two pieces of wire work are pending: damage rectangles on present, and a per-surface opt-in for pointer motion.
