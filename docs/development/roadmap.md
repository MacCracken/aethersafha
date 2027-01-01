# aethersafha — Roadmap

> What ships next, in what order, and against which gates. **Only open work lives here:** when an item ships it
> leaves this file, and its story is in the [`CHANGELOG`](../../CHANGELOG.md). Live state is in [`state.md`](state.md),
> and the Rust original's API map is [`002-rust-public-api-map.md`](../architecture/002-rust-public-api-map.md).
> Item numbers (D2, SK2) stay stable, because source comments and ADRs cite them. `CL-`, `R-`, `STATE-` and `SVC-`
> numbers are findings in [`../audit/2026-11-06-audit.md`](../audit/2026-11-06-audit.md).

## v1.0 criteria

- [x] Rust parity closed and `rust-old/` deleted (the Rust lives on in tag `0.17.5`)
- [x] Benchmarks in `docs/benchmarks.md`, with `scripts/bench-history.sh` keeping the history
- [x] Runs on agnos via bhumi, iron-proven: `--selftest` exits 95, keyboard and pointer work, every frame layer
      is on the GPU
- [x] CHANGELOG complete from v0.1.0: every tag has an entry
- [ ] Test coverage ≥ 80%. Reference coverage is **70%** (1,146 of 1,623 fns); CI's floor is `--min 69`. See 0.25.x
- [ ] Security audit pass. The first ran at 0.18.2 ([`2026-11-06-audit.md`](../audit/2026-11-06-audit.md)); it is
      closed when 0.18.x's iron checks pass and no finding above LOW stays open

## Paused on 2027-01-01

The maintainer paused the desktop arc after 0.22.1. Nothing is half done: everything that was begun is released. Who takes it up again begins here:

1. **The burn.** Nothing after the burn of 2026-08-22 has run on iron, and most of what is open below waits for it: D1 and D16 say where a frame's time goes, D17 and D19 are
   the first pointer and the first icons that a graphics card draws, and B1 is a client that goes. The card is [`burn-card-next.md`](burn-card-next.md).
2. **D18 and D7**, which need no iron.
3. **0.23.x, present and pacing**, once D1 has answered.

The icons are in rekhachitra until there are enough for a package of their own (SH9). A second set, in colour, is an idea with two drawings so far
(rekhachitra's `icons/README.md`).

## The release lines

| Line | Theme | Owner | Gate |
|---|---|---|---|
| **0.18.x** | Hardening: prove 0.18.2 on iron, read the phase line, clear the cleanup list | here, burn | a burn |
| **0.19.x** | The shell, a desktop you can see: window list, clock, launcher, readable controls, settings that last | here, rupa, dhancha, crab, zugot | 0.18.x |
| **0.20.x** | Input: the Super key, and who may take focus | here, setu, puka, dhancha | 0.18.x |
| **0.23.x** | Present and pacing: damage, band present, a Linux frame clock | setu, bhumi, here | D1's answer |
| **0.24.x** | Protocol depth and client identity | setu, here, clients | 0.20.x |
| **0.25.x** | Library code wired, and coverage to 80% | here | the arc above |
| **0.26.x** | The foreign-app lane | mehman, here | 0.24.x |
| **1.0.0** | Every v1.0 criterion ticked | | |

Input and every line after it moved up one on 2026-12-26, when the shell took 0.19.x. Older text that says 0.19.x for
input, or 0.23.x for the foreign-app lane, means the numbers before that.

0.21.0 brought the new pointer and 0.22.0 the programs' icons, both ahead of the lines that had those numbers (operator,
2026-12-31). So the four lines after input moved up two on 2027-01-01: present and pacing was 0.21.x, and the foreign-app
lane 0.24.x.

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
| D17 | **The pointer through `#92` op 0x02** (0.21.0; burn card §1e): two masks of a byte a pixel in the theme's colours, over both flip buffers, and what they cost. The op has run on iron, and so has a mask with a shape in it (`/bin/gpucov`), but no pointer. | needs iron |
| D19 | **The programs' icons through `#92` op 0x01** (burn card §1f): 1,024 bytes each out of the glyphs' slot, in the launcher and the Leave panel. The op has run on iron for client surfaces, and never out of a slot that is written between two of them. The panel's are in its picture and need nothing new. | needs iron |
| D5 | **Theme repaint on the GPU path**, reported 2026-08-18 and not reproduced. QEMU covers only the CPU path. | unconfirmed |
| D8 | **Does a Keychron media key move the cursor?** Declare one keypress in advance. (The `#86` slot ceiling this row also carried is closed: 16 on all three compositor runs of 2026-08-22.) | open |
| D4 | **`ls` in puka lays out for puka's window.** The per-terminal window size is built: agnos `CH_WINSZ_SET` / `CH_WINSZ_GET` (1.57.17), set by puka 0.7.4 and read by kriya 1.9.5. The fault was seen on iron on 2026-08-22, and the repair has not run there. | needs iron |
| B1 | **What the GPU path does when a client goes or changes size has never run** (0.18.2, and two repairs in 0.19.9). `--selftest` first: 79 is a surface smaller than its window, wrong in one of the two flip buffers. Then two checks, each in a run of its own, because both can have a copy refused and the exit report has one count for the run. **(1) A program ends** (burn card §1b). Quit puka from its own shell: its window goes by itself and leaves nothing behind in either flip buffer, and the GPU path survives, which is one `frame path` line for the whole run. Then a program that is killed: its title bar says `(gone)`, and a notice says how it ended. **(2) A client is enlarged** (§1c), on several CPUs. Drag a grip slowly outwards, then maximize, with puka (`#87`) and with crab (`#92` op 0x01). The window's body shows beside the old buffer until the client answers, and no `frame path` line may say CPU for longer than one motion inwards takes. A client built on setu 0.12.0 or older can show its body colour for a frame, because that setu frees the old slot right after the COMMIT. | needs iron |

### Here

| # | Item | State |
|---|---|---|
| D18 | **Where the GPU refuses a run of text, the pointer goes under the windows.** The text and the chrome move to the CPU from the next frame on, and the pointer with them, but the frame stays the GPU's: `ae_gpu_frame_plan` asks for the pointer's own latch and not for the text's. Every client surface then lies over the pointer. Seen on 2026-12-31 with the kernel's GPU calls played on Linux; it was so before the new pointer. Either the plan asks for both, or the pointer stays on the card when only the text has left it. | open |
| D7 | **A wedged compositor writes no log.** The `/klug.txt` spill covers a crash and a quit, but not a hang. | open |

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
| SH4 | **Controls you can read: what is left, in the clients.** This repo's half and rupa's are done, and dhancha's and crab's too (0.15.0 and 0.12.2, 2026-12-29). **The accent means where the keys go, and nothing else** (operator, 2026-12-26); a test in each finds it only on the thing that has the keys. Left after that: abacus and puka on that dhancha, and their own drawing held to the same rule. | dhancha, crab | rupa's release |
| SH9 | **The icons in a package of their own**, when there are many of them (operator, 2027-01-01). Until then they are compiled in, out of rekhachitra. | rekhachitra, zugot, here | more icons |

## 0.20.x — input

### The Super key replaces Ctrl as the chrome modifier (planned; operator, 2026-10-09)

Every chrome key is a chord with Ctrl or Super (`input_map`, `src/input.cyr`; the claimed set is in
[`001-setu-client-contract.md`](../architecture/001-setu-client-contract.md) §3). Any other key pressed with Super is nobody's. With
Ctrl it is the focused window's if that one asked for such keys (`SETU_SURF_CHORDS`), and each key then says what is held. So a terminal can
have every Ctrl chord but the eleven that the desktop claims. Rust had no compositor shortcuts at all: every key went to the focused surface with its modifier
mask. This is therefore desktop work, not parity. Super comes as the HID usages 0xE3 / 0xE7: on Linux from evdev 125 / 126, on
agnos from two bits of the boot report's modifier byte, which the kernel sends on since 1.59.2 and bhumi reads since 1.5.3.
Both are verified in QEMU, and no real keyboard has been tried.

| Step | What | Owner | Gate |
|---|---|---|---|
| SK3 | The flip: the compositor stops claiming Ctrl, and Super is the only chrome modifier. Then Ctrl with Tab, Q and F2 to F10 are a window's too, if it asked for the keys with Ctrl. A client that did not ask gets none it does not get now, so nothing of its breaks. The claimed set in the client contract changes for the fourth time. Here that is what `act_of_chord` and `route_chord_is_windows` answer for Ctrl alone, and the launcher's rows, which name Ctrl. | here | Super seen on a real keyboard (SK4) |
| SK4 | On iron, the Keychron's Super key through agnos's HID boot path: one tap, declared in advance on a burn, like D8 (burn card §1d). Which bit the key sets, and whether its Mac / Windows switch moves it, is its firmware's. It needs agnos 1.59.2 and a desktop on bhumi 1.5.3. | burn | before SK3 reaches iron |

### Who may take focus

- **I1 (CL-4): any client's first present takes keyboard focus,** with no operator action and no rate limit, so a local
  process can reconnect while the operator types and read keystrokes meant for another client. This matches Rust's
  `create_window` focus and is not an ADR 0003 divergence, so changing it is a decision: focus only a window the operator
  launched, and map the rest unfocused. It needs an ADR. Since a client can close its own window it is one step worse: such a
  process can present, take the focus and be gone a frame later, with no window left to show that it was there.
- **A window that closes by itself hands the focus on,** and the next window gets what is being typed. A key that is held
  repeats there as a fresh press: Enter after `exit` in a terminal opens what crab has selected. The launcher and the Leave
  panel pass over a key that was down when they came up, and a window that gets the focus this way has no such guard.

## 0.23.x — present and pacing

| # | Item | Owner | Gate |
|---|---|---|---|
| D2 | **Present-protocol damage.** setu has no damage concept, and every live surface is re-read or re-blitted every frame whether or not it committed. ⛔ A title that a client changed is damage as well, and nobody counts it: the title bar is right today because such a window is repainted whole (`win_say`, `src/window.cyr`). A maximized 2560×1408 terminal moves about 28.8 MB per frame. This needs COMMIT as an opt-in change signal, plus dirty rects. It also settles the toolkit boundary's C4a. | setu, then here | after D1 |
| P1 | **Band or skip the Linux present.** Every CPU frame falls to a full-frame `bhumi_backend_present`. Measured by proxy at 2,140 µs against 13 µs for 19 rows, so after 0.18.2 present costs more than render. Needs a bhumi band export, and the panel, notifications, focus and titles must join the band. | bhumi, then here | D2's damage model |
| P2 | **A Linux frame clock.** The only pacing is the agnos yield, so the Linux loop spins one core whatever a frame costs, and a faster frame only spins faster. | here | none |
| P3 | **Skip an unchanged window.** Measured 561 → 24 µs on an idle frame, but focus, title and z-order changes are not in the damage model, so it would draw stale: a title now changes with every page of a browser. Do it after P2, or it only spins faster. | here | P2 and D2 |
| P4 | **Mixed GPU and CPU frames (LC-4).** The plan is all-or-nothing, so one client on a slot the GPU cannot read keeps every window on the CPU while it is on screen. That beats the permanent demotion it replaced, but the cost falls on the other clients. A window dragged narrower than its buffer does the same until its client answers, because `#87` and `#92` take no stride; one that is enlarged no longer does. | here | after D1 |

## 0.24.x — protocol depth and client identity

| # | Item | Owner | Gate |
|---|---|---|---|
| D9 | **Protocol depth owed by ADR 0002:** fullscreen and other client state requests, size hints, dialogs, popups, drag-and-drop, IME, output info and scale, pointer leave and horizontal scroll. ✅ Done: the clipboard (0.18.6), and since 0.20.0 a title, and in the place of a version handshake the question what the desktop can. | setu, then here | none |
| D6 | **crab has no maximize view.** | crab | open |
| I2 | **A buffer id is not bound to the client naming it (CL-10).** One client can show another's pixels in its own window, on screen only. On Linux compare the file's owner with `SO_PEERCRED`; agnos needs a kernel grant. | here, agnos | open |
| I3 | **The default rendezvous is `/tmp/setu-display.sock` (CL-11),** with no mode or peer check, so another uid can squat it. Move the default under `$XDG_RUNTIME_DIR`, mode 0600, and refuse a foreign node loudly. | setu, then here and every client | open |

## 0.25.x — library code wired, and coverage

| # | Item | Owner | Gate |
|---|---|---|---|
| D10 | **Wiring library code (new work, not parity):** a system screenshot through `screen_capture` (it doubles as the `--ppm` pixel oracle), a recording consumer, and gestures once touch exists. On iron a screenshot needs the CPU path for that frame or a kernel read-back. Each wiring owes its caps: suggestions, active apps, agent permissions, gesture lists, requires-action notifications and stopped recording sessions all grow without one today. ⛔ Agent capture is not part of this: setu carries nothing agent-shaped (`setu/src/proto.cyr`), so it goes through daimon's screen API, which daimon has on file. | here | none |
| D14 | **Per-window opacity (PX-2).** `win_set_opacity` has no caller, so the coverage slot uploads its 3.69 MB once per run. Wiring it makes that per frame: track a high-water mark and upload only that, first. | here | none |
| T1 | **Coverage to 80%.** Raise `--min` as it climbs, and never lower it to make a red run green. | here | none |

## 0.26.x — the foreign-app lane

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
- `scripts/burn/stage-tools.sh`'s exit list should gain three of the selftest's: 77, the far check never completed (0.18.2); 78, an
  opaque client's surface came back wrong (0.18.4); 79, a surface smaller than its window did (0.19.9).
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
