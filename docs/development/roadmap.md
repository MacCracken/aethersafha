# aethersafha — Roadmap

> What ships next, in what order, and against which gates. **Only open work lives here:** when an item ships it
> leaves this file, and its story is in the [`CHANGELOG`](../../CHANGELOG.md). Live state is in [`state.md`](state.md),
> and the Rust original's API map is [`002-rust-public-api-map.md`](../architecture/002-rust-public-api-map.md).
> Item numbers (D2, SK1) stay stable, because source comments and ADRs cite them. `CL-`, `R-`, `STATE-` and `SVC-`
> numbers are findings in [`../audit/2026-11-06-audit.md`](../audit/2026-11-06-audit.md).

## v1.0 criteria

- [x] Rust parity closed and `rust-old/` deleted (the Rust lives on in tag `0.17.5`)
- [x] Benchmarks in `docs/benchmarks.md`, with `scripts/bench-history.sh` keeping the history
- [x] Runs on agnos via bhumi, iron-proven: `--selftest` exits 95, keyboard and pointer work, every frame layer
      is on the GPU
- [x] CHANGELOG complete from v0.1.0: every tag has an entry
- [ ] Test coverage ≥ 80%. Reference coverage is **70%** (959 of 1,362 fns); CI's floor is `--min 69`. See 0.23.x
- [ ] Security audit pass. The first ran at 0.18.2 ([`2026-11-06-audit.md`](../audit/2026-11-06-audit.md)); it is
      closed when 0.18.x's iron checks pass and no finding above LOW stays open

## The release lines

| Line | Theme | Owner | Gate |
|---|---|---|---|
| **0.18.x** | Hardening: prove 0.18.2 on iron, read the phase line, clear the cleanup list | here, burn | a burn |
| **0.19.x** | The shell, a desktop you can see: window list, clock, launcher, readable controls, settings that last | here, rupa, dhancha, crab, zugot | 0.18.x |
| **0.20.x** | Input: the Super key, and who may take focus | here, setu, puka, dhancha | 0.18.x |
| **0.21.x** | Present and pacing: damage, band present, a Linux frame clock | setu, bhumi, here | D1's answer |
| **0.22.x** | Protocol depth and client identity | setu, here, clients | 0.20.x |
| **0.23.x** | Library code wired, and coverage to 80% | here | the arc above |
| **0.24.x** | The foreign-app lane | mehman, here | 0.22.x |
| **1.0.0** | Every v1.0 criterion ticked | | |

Input and every line after it moved up one on 2026-12-26, when the shell took 0.19.x. Older text that says 0.19.x for
input, or 0.23.x for the foreign-app lane, means the numbers before that.

Reactive repairs interleave as patches on the current line. A pin bump happens only when the operator asks for it or
the work needs it.

## 0.18.x — hardening

### Iron checks (the next burn)

The burn card is [`burn-card-next.md`](burn-card-next.md). QEMU exposes no AMD device, so a green QEMU run says nothing
about the GPU path; only iron does. Every item here has run on a host or not at all.

| # | Item | State |
|---|---|---|
| D1 | **Burn the phase instrument**, reading the `cumulative us (client blit, #84 flip, input, yield, period)` line. It decides D2: blit points to damage rects, but only if a client copy costs far more than one wait a row (D16); flip to vblank pacing, yield to the clients, input to the drain. Iron measured 7–15 fps on 2026-08-22. ⚠ The clear's timer read 0 because a GPU frame only queues the fill there; D16 times it. | needs iron |
| D16 | **Was the frame spent waiting, once per pixel row?** Through agnos 1.58.2, `#88` and a windowed `#87` waited for the GPU after every row. Both halves of the repair are built and neither is burned: 0.18.4 sends a full-width rect as one `#85` band and skips a body that an opaque client covers, and agnos 1.58.3 waits once for up to 256 rows. The evidence: with one terminal up throughout, 2026-08-22 took 150.4 ms for about 1,430 rows, 105 µs each, and agnos measured 108 µs a row by itself. Read fill time over fill packets on the `per GPU frame` line, after `/bin/gpucopy` exits 95 (burn card §1a). ⚠ Every timed window of that burn ran with `--bandbg`, so 0.18.3's own clear has no iron time. | needs iron |
| D5 | **Theme repaint on the GPU path**, reported 2026-08-18 and not reproduced. QEMU covers only the CPU path. | unconfirmed |
| D8 | **Does a Keychron media key move the cursor?** Declare one keypress in advance. (The `#86` slot ceiling this row also carried is closed: 16 on all three compositor runs of 2026-08-22.) | open |
| D4 | **`ls` in puka lays out for puka's window.** The per-terminal window size is built: agnos `CH_WINSZ_SET` / `CH_WINSZ_GET` (1.57.17), set by puka 0.7.4 and read by kriya 1.9.5. The fault was seen on iron on 2026-08-22, and the repair has not run there. | needs iron |
| B1 | **0.18.2's GPU branches have never run.** Quit puka from its own shell and read the `frame path` log line: the GPU path must survive a client's exit, and puka's title bar must say `(gone)`. Resize a client on SMP, because setu frees the old slot right after ATTACH. | needs iron |

### Here

| # | Item | State |
|---|---|---|
| D3 | **A client cannot close its own window.** When it exits, the window stays, marked `(gone)`, until the operator closes it or a new client needs the room; and a client's own `SETU_CLOSE` is rejected (`setu_hs_action`, state 3). | open |
| D7 | **A wedged compositor writes no log.** The `/klug.txt` spill covers a crash and a quit, but not a hang. | open |
| D13 | **A window changed during a gesture snaps back.** A drag or resize rebuilds the rect from the press-time anchor (`src/route.cyr`), so a keyboard chord that maximizes or moves the window while the button is held is undone by the next motion, and a maximized window keeps WS_MAXIMIZED with the anchored rect. End the gesture when the window changes under it. | open |
| B3 | **agnos client rows are append-only and spawned children are never reaped** (CL-9, STATE-5). The ninth launch of a session is refused, and each exited child pins 1 of 48 process slots (16 before agnos 1.58.0). Nothing blocks it: `waitpid`#4 is a non-blocking poll. Keep the pid `ae_client_spawn` throws away, reap by that pid and never by wait-any, close the compositor's own end of the channel, then reuse the row. | open |
| D17 | **A buffer smaller than its window sends the whole desktop to the CPU.** `ae_gpu_window_admissible` refuses the window and the plan is all-or-nothing. puka rounds down to whole 8×16 cells, so a maximized puka is asked for 1,384 rows, attaches 1,376, and does this every time (the real check, run 2026-12-26). Blit the buffer at its own size and let the body show around it; a buffer larger than its window keeps the CPU path. Any snapping needs this first. | open |

### Cleanup

- `README.md`'s build steps still begin with `cyrius lib sync --full`, which has been wrong since 0.16.27.
- `programs/puka_desktop_probe.cyr` does not build (`ae_bhumi` undefined, reachable). CI builds no program, so nothing
  catches this; CI should build them.
- **`"sys"` can be declared.** `src/sysprobe.cyr` includes `lib/sys.cyr` by path because declaring it once compiled
  nothing in. The declared form built on 6.6.11 and has not been re-measured since. Moving to it and correcting that
  file's comment is its own change.
- **`map_u64` is walked by hand in three places** (`ai_features.cyr:671`, `security_ui.cyr:970`, `plugin_host.cyr:427`).
  Each breaks silently if its layout changes. An iterator would need a cyrius issue.
- **`--aarch64` does not build** (`SYS_UNLINK`, `src/setu_dispatch.cyr:55`), so the asm rows' fallback arms are compiled
  by nothing. Nothing ships for aarch64 yet.
- CI could add `cyrius deps --locked`: a stale lock passes today, because `cyrius deps` rewrites it.
- **`src/daimon_client.cyr` gives two reasons for doing nothing on agnos, and neither holds.** A connect can return at once
  (`sys_sock_connect_dl`, agnos 1.57.18), and a SYN to a closed port draws a reset. The agent count can work there.

## 0.19.x — the shell

Its own line, and its number, by operator decision (2026-12-26). Most of it needs neither the Super key nor a faster frame. The case for each
row, the evidence and the pictures are in [`planning/desktop-design-ideas.md`](planning/desktop-design-ideas.md).

**Its ADR is [0005](../adr/0005-the-shell-is-designed-not-ported.md).** `CLAUDE.md` allows a divergence from Rust only with one, and
this is new design: the panel, the launcher, the welcome card, Ctrl+Tab and where windows open all stop matching the port.

| # | Item | Owner | Gate |
|---|---|---|---|
| SH1 | **A window list, and a previous-window key.** One labelled entry per window on the panel, in opening order. An entry never moves, never merges, and stays when its window is minimized; a click goes to the window. Ctrl+Tab goes back to the *last* window; today it takes the one raised longest ago. The list needs an order of its own, because `comp_windows` is the stacking order. Draw the panel into one buffer that is redrawn only when a word on it changes: 16 titles and 16 entries pass the 48 text runs a GPU frame allows, and a full-width strip at `x = 0` is a single `#87` packet. That buffer takes one of the 16 `#86` slots. *Done when* the entries equal the open windows after 1,000 random steps, and changing focus never changes their order. | here | none |
| SH2 | **A clock, named status, and a way to leave.** The time is already read on every tick and never drawn. Name the gauges, and draw nothing that is not measured: the network dot is never fed, and agnos has no idle count for cpu. A Leave panel lists what is still running, then offers quit, restart and power off (`sys_reboot` is vendored and has no caller). agnos has no time zone, so the offset is a setting (SH5). | here | SH5 for the offset |
| SH3 | **A launcher you can search and click.** Programs, open windows and desktop acts, from one table of acts that also feeds the keys and the tests. One written matching rule: exact, alias, prefix, start of a word, anywhere. Enter always runs the highlighted row. Three things come first: a key-to-character table in a shared library (puka, thoth and jalwa each carry their own, and ADR 0002 lists the keymap as owed); draw order for overlays, because the GPU path draws all their rects and then all their text; and moving the harnesses that pick a launcher row onto `--spawn NAME`, since 19 scripts mention Ctrl+F2. A small file per program replaces the rows in `main()`; zugot already writes a `.desktop` for jalwa at that point. jalwa and cyrius-doom are listed since they take the size they are given. The 14-entry registry in `src/shell.cyr:351` has no reader; retiring it is a row in ADR 0004. | here, zugot, and the library that gets the table | D17 |
| SH4 | **Controls you can read: what is left, in the clients.** This repo's half and rupa's are done. Text on accent in crab's pane header and dhancha's grid is 1.28:1 in MUDRA dark: `on_accent` is the ink for it. **The accent means where the keys go, and nothing else** (operator, 2026-12-26), so crab's marked entries stop using it, and in a window that does not have the keys neither the caret nor the focused control shows it. *Done when* a test in each finds the accent only on the thing that has the keys. | dhancha, crab | rupa's release |
| SH5 | **The desktop remembers.** Theme, wallpaper, clock offset and where each program's window was, in one small text file a person can edit and a second file for places. Write a new file, then rename it over the old one. A bad file keeps the last good settings and names the line. Fixed buffers, because the heap never frees. Position only: a remembered *size* waits for size facts on the wire (D9). | here | none |
| SH6 | **An empty desktop that helps.** With no window open, a few clickable lines: open the launcher, open a terminal, list the keys, leave. They go when a window opens and come back when the desktop is empty, so there is no first-run state to keep. The welcome card goes. | here | SH2, SH3 |
| SH7 | **A settings app.** One place to change by mouse what is a key or a file today: the theme, the wallpaper, the clock's offset, and later text size and reduced motion (operator, 2026-12-29). A program of its own over dhancha and cylander, started from the launcher like the others, and no part of the compositor. It edits the file of SH5 and the desktop takes the change at once, so whoever prefers the file loses nothing. ⚠ **To settle first: whose the file is.** If only the desktop and this app read it, it stays here. If programs read it too, reading, writing and watching it is a library, as takhti is for the clipboard. A program's own setting, such as abacus's theme, stays that program's. *Done when* each setting changed there is still so after a restart, and one changed in the file shows there. | its own repo, here, a library if needed | SH5 |

## 0.20.x — input

### The Super key replaces Ctrl as the chrome modifier (planned; operator, 2026-10-09)

Every chrome key today is a Ctrl chord (`input_map`, `src/input.cyr`; the claimed set is in
[`001-setu-client-contract.md`](../architecture/001-setu-client-contract.md) §3). Any other key pressed while Ctrl is
held is swallowed, because the wire carries no modifier state. So no client sees a Ctrl chord but
Ctrl+C, X, V and A when it asked for the clipboard (0.18.6), and a terminal cannot receive the others. Rust had no compositor shortcuts at all: every key went to the focused surface with its modifier
mask. This is therefore desktop work, not parity. bhumi already emits Super as HID usages 0xE3 / 0xE7 on both targets.
That is verified in QEMU for Linux (evdev 125 / 126); on agnos it comes from the boot report's modifier byte and has not
yet been seen on iron.

| Step | What | Owner | Gate |
|---|---|---|---|
| SK1 | Super becomes a second chrome modifier: `input_mod_track` folds 0xE3 / 0xE7, and every chrome action answers Super as well as Ctrl. Settle the binding table first: keep the F-keys or move to Super + letters and arrows, and decide whether a bare Super tap opens the launcher. Verified with `scripts/qemu-linux-input.sh`. | here | none |
| SK2 | Modifier state on key events (ADR 0002 lists it as owed). puka turns Ctrl + letter into a control code, and dhancha exposes the mask. | setu, puka, dhancha | can run beside SK1 |
| SK3 | The flip: the compositor stops claiming Ctrl, Ctrl chords reach clients with their modifiers, and Super is the only chrome modifier. The claimed set in the client contract changes for the third time, and `scripts/qemu-linux-input.sh` gains Super chords (QMP qcode `meta_l`) plus a check that a Ctrl chord reaches the focused client. | here and the clients | SK1 and SK2 |
| SK4 | On iron, the Keychron's GUI key through agnos's HID boot path: one keypress, declared in advance on a burn, like D8. | burn | before SK3 reaches iron |

### Who may take focus

- **I1 (CL-4): any client's first present takes keyboard focus,** with no operator action and no rate limit, so a local
  process can reconnect while the operator types and read keystrokes meant for another client. This matches Rust's
  `create_window` focus and is not an ADR 0003 divergence, so changing it is a decision: focus only a window the operator
  launched, and map the rest unfocused. It needs an ADR.

## 0.21.x — present and pacing

| # | Item | Owner | Gate |
|---|---|---|---|
| D2 | **Present-protocol damage.** setu has no damage concept, and every live surface is re-read or re-blitted every frame whether or not it committed. A maximized 2560×1408 terminal moves about 28.8 MB per frame. This needs COMMIT as an opt-in change signal, plus dirty rects. It also settles the toolkit boundary's C4a. | setu, then here | after D1 |
| P1 | **Band or skip the Linux present.** Every CPU frame falls to a full-frame `bhumi_backend_present`. Measured by proxy at 2,140 µs against 13 µs for 19 rows, so after 0.18.2 present costs more than render. Needs a bhumi band export, and the panel, notifications, focus and titles must join the band. | bhumi, then here | D2's damage model |
| P2 | **A Linux frame clock.** The only pacing is the agnos yield, so the Linux loop spins one core whatever a frame costs, and a faster frame only spins faster. | here | none |
| P3 | **Skip an unchanged window.** Measured 561 → 24 µs on an idle frame, but focus, title and z-order changes are not in the damage model, so it would draw stale. Do it after P2, or it only spins faster. | here | P2 and D2 |
| P4 | **Mixed GPU and CPU frames (LC-4).** The plan is all-or-nothing, so one client on a slot the GPU cannot read keeps every window on the CPU while it is on screen. That beats the permanent demotion it replaced, but the cost falls on the other clients. | here | after D1 |

## 0.22.x — protocol depth and client identity

| # | Item | Owner | Gate |
|---|---|---|---|
| D9 | **Protocol depth owed by ADR 0002:** title and app_id, fullscreen and other client state requests, size hints, dialogs, popups, drag-and-drop, IME, output info and scale, pointer leave and horizontal scroll, and a version handshake. ✅ The clipboard is done (0.18.6). | setu, then here | SK2 |
| D6 | **crab has no maximize view.** | crab | open |
| I2 | **A buffer id is not bound to the client naming it (CL-10).** One client can show another's pixels in its own window, on screen only. On Linux compare the file's owner with `SO_PEERCRED`; agnos needs a kernel grant. | here, agnos | open |
| I3 | **The default rendezvous is `/tmp/setu-display.sock` (CL-11),** with no mode or peer check, so another uid can squat it. Move the default under `$XDG_RUNTIME_DIR`, mode 0600, and refuse a foreign node loudly. | setu, then here and every client | open |

## 0.23.x — library code wired, and coverage

| # | Item | Owner | Gate |
|---|---|---|---|
| D10 | **Wiring library code (new work, not parity):** a system screenshot through `screen_capture` (it doubles as the `--ppm` pixel oracle), a recording consumer, and gestures once touch exists. On iron a screenshot needs the CPU path for that frame or a kernel read-back. Each wiring owes its caps: suggestions, active apps, agent permissions, gesture lists, requires-action notifications and stopped recording sessions all grow without one today. ⛔ Agent capture is not part of this: setu carries nothing agent-shaped (`setu/src/proto.cyr`), so it goes through daimon's screen API, which daimon has on file. | here | none |
| D14 | **Per-window opacity (PX-2).** `win_set_opacity` has no caller, so the coverage slot uploads its 3.69 MB once per run. Wiring it makes that per frame: track a high-water mark and upload only that, first. | here | none |
| T1 | **Coverage to 80%.** Raise `--min` as it climbs, and never lower it to make a red run green. | here | none |

## 0.24.x — the foreign-app lane

| # | Item | Owner | Gate |
|---|---|---|---|
| D11 | **ADR 0002's "mehman owes":** multi-window guests; guest-driven title, state and size; input and focus; clipboard; real pixels (mehman ADR 0004). | mehman, then here | D9 |

## On hold, and owned elsewhere

**Owned by agnos, tracked here because the desktop feels them:**
- One GPU wait for up to 256 rows is in agnos 1.58.3 (D16). On an older kernel a 640×384 terminal still costs 1,350 waits a
  frame, 828 of them a window border's two 1 px sides.
- Keystrokes lost at holds of about 100 ms (1.56.41). The recorded cause is contradicted by the code, and agnos's open
  list no longer carries it, so nobody owns it.
- `#72` and `#73` have no owner gate, so a client can read or write the compositor's glyph and wallpaper slots directly.
- `scripts/burn/stage-tools.sh`'s exit list should gain 77, the selftest's "far check never completed" (0.18.2).
- agnos's aarch64 build compiles and links since 1.57.13 and has never booted.

**On hold by operator ruling (2026-08-17): M6-B, Linux as a display target.** Two items are left for when it resumes:
- B2, a pixel oracle CI can diff; D10's screenshot provides it.
- B7, the client-side Linux gaps: in puka, `PUKA_SHELL` is a compile-time constant, and `pty_spawn` reports the pid before
  `execve` succeeds; in crab, `readdir`, `stat` and the input loop are agnos-only.

DRM/KMS becomes a second bhumi backend after fbdev.

**Toolkit boundary.** C4a's remaining question belongs to setu: whether COMMIT becomes the opt-in change signal, which is
the same decision as D2. **C4b, the `murrahir` EditorGUI port: do not start, scope or clone it** until C4a closes
(operator, 2026-08-16).

## Standing rulings — do not re-derive

- **Wayland is refused, not ported** (ADR 0001). Foreign Wayland and X11 apps go through mehman's firewalled compat lane.
- **The GPU path is the agnos ring-3 band (`#82`–`#94`) by direct syscall.** There is no `[deps.mabda]`, and there should
  not be one. QEMU exposes no AMD device, so a green QEMU run says nothing about the GPU path; only iron does.
- **A wallpaper is an image**, a PNG or a JPEG decoded by chitra. Generative and shader wallpapers are deleted, not
  deferred (operator, 2026-08-16).
- **App-facing behaviour lives in dhancha, not the compositor.** Any procedurally generated visual content goes in a
  library, never in the compositor or the kernel (operator, 2026-08-16).
- **`#91 gpu_blit_bb` is falsified for this architecture**, because every window is a live client surface re-composited
  each frame. **Batched `#92` is not reachable** without a slot model or an ABI field (`planning/desktop.md:396-412`).
- **Check the op list before calling a gap structural.** C3's "structural" cliff turned out to be one missing primitive.
- **A producer that writes alpha 0 ghosts additively under `#92`** (`out = src + dst`), so every client buffer must write a
  real alpha byte.
- **Linux is a real display target** (fbdev first, DRM/KMS later). It is on hold, not cancelled.
- **Retired with the Rust original (ADR 0004):** the app layer (`apps.rs`), `theme_bridge`, `shell_integration`, quick
  settings with `KeyboardNavConfig`, the three HUD widgets, and the inert flags `--backend`, `--kiosk`, `--no-ai`,
  `--high-contrast` and `--accessibility`. **`gestures` stays dormant:** it is tested library code with no touch path yet.
- **A module that was library-only in Rust and is library-only here is at parity.** Wiring one into the desktop is new work.

## Out of scope for v1.0

- Running foreign Wayland or X11 clients natively. That is mehman's firewalled lane (ADR 0001).
- Enforcing plugin sandbox profiles with kavach. Rust's profiles were data only, so this would be new scope.
