# Iron burn card — NEXT (supersedes burn-card-2026-08-22.md)

⛔ **ONE QUESTION DECIDES THE NEXT MONTH OF WORK: where does the frame go?**
The 2026-08-22 burn measured **63.8 ms, then 150.4 ms per frame**. ⚠ What was said about it since does not hold:
- **The clear was not exonerated.** Its timer read 0 because it saw the clear queued, not filled. And both windows ran with
  `--bandbg`, a 414-row clear; the run without it was quit before it printed a time.
- **The rise is not evidence about typing.** The first window averaged in the empty desktop before puka opened.

**The best explanation is one GPU wait per pixel row.** The second window had puka up throughout: 150.4 ms over about
1,430 rows is **105 us a row**, and agnos measured 108 us a row by itself (its 1.56.30). agnos 1.58.3 waits once for up to 256 rows; §1a tests it.

## Before flashing
- `scripts/check-dep-tags.sh` (local only — needs the siblings)
- `PUKA_TERMINAL=1 scripts/burn/stage-tools.sh --build` — ⚠ without `PUKA_TERMINAL=1`, `/bin/puka` is
  setu's `present_probe` and there is no terminal to test
- `scripts/burn/burn-prep.sh` — must exit 0 (sweep green)
- then **run nothing in agnos** — `check.sh` / `test.sh` rebuild `build/agnos` without the burn flags
- flash: `sudo ./scripts/install-media.sh --update-all` — ⚠ NOT `--update`; the oracle is
  `run /bin/<tool>`, and an ESP-only refresh pairs a new kernel with a STALE tool, silently

## 1. THE PHASE LINE — the whole point of this burn
⚠ Quit, and do not choose Restart or Power off, before the log is saved: `klug` reads it from the shell.

Open puka (Ctrl+F2, Enter), type for ~20 s, quit (Ctrl+Q twice: it asks). Read ALL of these — every 120 frames, and
again AT EXIT (so a short run still testifies):
- `aethersafha: frame cost us THIS WINDOW (frames, frame, clear, clear pct, dropped, period)`
- `aethersafha: cumulative us (render, present, other)`
- ⭐ **0.16.27:** `aethersafha: cumulative us (client blit, #84 flip, input, yield, period)` — and
  `aethersafha: AT EXIT, cumulative us (client blit, #84 flip, input, yield, period)`

⛔ **Before 0.16.27, `present` also held the `sys_sched_yield` and the vsync-paced `#84` wait, and input
and the loop period were not timed at all**, so "present dominates" could not have said WHY. Blit and flip
are now inside present; input, yield and period outside the frame. `-1` = not measured on that path.
- ⭐ **First divide client blit us by the client copy packets of §1a's line.** If that is close to fill us / fill packets, the
  cost goes with the rows and not the bytes. The next rule is for a figure far above it.
- **client blit dominates** ⇒ the per-window composite of a whole surface every frame ⇒ damage /
  change-signal in the present protocol (~28.8 MB/frame at 2560x1408 vs 983 KB at 80x24). Go there next.
- **`#84` flip dominates** ⇒ the frame is WAITING for vblank — work is pushing each flip past a vblank
  (iron's 150,387 us is 9.0 × 16.7 ms, 67,466 is 4.0). The fix is pacing, not blit volume.
- **yield dominates** ⇒ the clients' own work (puka re-rendering its grid) while the compositor waits.
- **input dominates** ⇒ the kbscan/ptrscan drain or the key/pointer dispatch.
- **render dominates** ⇒ the compositor's own drawing; instrument inside `render_desktop`.
Host baseline (0.16.27, no clients, 240 frames): period 1,090 = input 4 + frame 1,084 (render 345 +
present 728 + other 11); blit, flip and yield `-1` — those paths are agnos-only.
- **other dominates** ⇒ the cost is client polling / setu dispatch / input, none of which is timed yet.
⛔ Do NOT re-run the `--bandbg` A/B. It never had a timed control; §1a replaces it.
⚠ `dropped` must be 0. Nonzero means `#95` refused calibration and NOTHING here is trustworthy.

## 1a. THE WAITS — gpucopy first, then the desktop
Through agnos 1.58.2 the kernel waited for the GPU after every pixel row it filled or copied. 1.58.3 waits once
for up to 256 rows, and aethersafha 0.18.4 sends fewer rows: a full-width rect is ONE `#85` band, and a body that an opaque client
covers is left out. ⚠ Burn both together; 0.18.4 on an older kernel should take about 150 ms a frame.

1. **`run /bin/gpucopy`. It must exit 95 before anything else runs.** It sends 600-row rectangles, moves them by one row each way,
   and compares every pixel. **87 or 88** means rows sent back to back do not keep their order on this GPU: a kernel fault, so
   stop. **85, 86, 89** name another wrong picture. **84** is a refused, timed-out or faulted call. ⛔ After any red, save the
   log and reboot: the kernel refuses every later fill, so the next program's exit code is an echo.
2. `run /bin/aethersafha --selftest` must exit 95. **78** means an opaque client's copy came back wrong.
3. `run /bin/aethersafha`, open ONE puka, leave its size alone, wait ~20 s without typing, Ctrl+Q twice.

Read at exit: `aethersafha: per GPU frame (fill rects, fill packets, fill us, client copy packets)`, and `frame` on the line above
it. The means start over at the first client, so the empty desktop is not in them. At 2560x1440 with one 640x384 puka, expect
about **1,000 fill packets** and **384 client copy packets**.
- ⭐ **fill us divided by fill packets.** About 105 was the old price. Far below it ⇒ the waits were the cost, and the frame
  should have fallen from 2026-08-22's 150 ms with it.
- **Still near 105** ⇒ the GPU itself takes that long per packet, and one wait bought nothing. The next step is then fewer
  packets: a window border's two 1 px sides are 828 of them.
- **fill us fell and `frame` did not** ⇒ the frame waits for something else. Read `#84` flip first, then client blit.
- ⛔ `#85 gpu_fill refused a full-width band` ⇒ fills went back to `#88`: right picture. A 14.7 MB packet is not too slow (agnos
  timed 32 MB at 848 us), so look for a `FORENSIC BLOCK` in the log.
- ⚠ No hole may show where a window's body should be.
4. Only if step 3 is unclear: `run /bin/aethersafha --rowfill`, the same again. It fills as 0.18.3 did, about 2,900 packets.

## 2. Regressions to confirm still fixed
- `ls` in puka returns content (the `#97` PTY-descendant fix).
- Panel: **mem** shows a real %, **cpu** and **disk** show `--%` — never a fabricated 0%.
- `#86` slot budget prints **16 on every compositor run of the boot** (it read 16/16/16 last time;
  it used to fall 16 -> 15 -> 14 -> 13).

## 3. STILL OWED — not exercised on 2026-08-22
- **H5 media key.** Declare it in advance, press a Keychron media key, watch the cursor. Open since
  2026-08-16. The mouse bound (`boot-mouse interfaces bound: 1`) and `ptrscan` reached ring 3, but no
  motion or click was ever driven.
- **Theme repaint on the GPU path.** Press **Ctrl+F3** with a client open — bare F3 is the client's since
  0.16.26. No theme lines appeared in the last log at all, so this remains unreproduced rather than fixed.

## 4. Known-open, expect to see it
`ls` multi-column output wraps in puka (`#60 winsize` returns the ~320-col CONSOLE grid, not the
window); `ls -l` renders correctly. Not a regression — the missing per-PTY window size.
