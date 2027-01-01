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
2. `run /bin/aethersafha --selftest` must exit 95. **78** means an opaque client's copy came back wrong. **79** means a surface
   smaller than its window did, in one of the two flip buffers; the log says which frame, 4 or 5, and what each step answered.
   ⚠ After a 79 leave out §1c: the picture is known to be wrong there.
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

## 1b. PROGRAMS THAT END — a run of its own, not the one of §1a
A window goes with a program that ends with 0. It has run on Linux with real processes; the kernel's side of it (the channel
that is closed, the wait, the exit code) needs an AGNOS kernel, and the screen needs this GPU.

1. **Open puka and type `exit`, ten times over.** Each time the window goes by itself and the next Ctrl+F2 opens another: the
   ninth launch of a session used to be refused. The log has ten times
   `aethersafha: a program has ended: puka -- Exit 0: it reported no error.` and never `client table full`.
   - ⭐ **`frame path` is there once for the whole run.** A second line means that the frames went to the CPU when a client went.
   - ⛔ Look where the window was: a rect that blinks or stays there is one flip buffer that was not painted.
   - Did `(gone)` show in the title bar for a frame before the window went? Say so; it is no fault. The program and the desktop
     are on two CPUs then.
   - `a client's slot was refused` says that one frame named a buffer the kernel had just freed. The line comes once a run, and
     `at exit — copies of a client's surface that the GPU refused:` has the number. Up to one for each program that ended is fine.
   - Read `frame` and `period` of the report around a close: the kernel frees all of a program's memory inside the desktop's call.
2. **After the ten, the `#86` slot budget** at the next start of the desktop still prints 16.
3. **A program that breaks.** `kill -9` puka's process from a second puka. Its window stays, `(gone)` in the title bar, and a
   notice says `Signal 9 ended it.` Close the window with Ctrl+F4: the notice goes with it.
4. **Ctrl+F5 while a window's edge is held** with the mouse, then move on, then let go. The window stays maximized, and the log says
   `a drag or resize ended early -- its window was changed or has gone`. ⚠ With that line, a missing `drag released` is no fault.
   ⚠ Pull the edge outwards, not inwards: a window narrower than its buffer is drawn on the CPU until the client answers, and
   `frame path` then has more lines than step 1 allows.
5. **Type fast into puka and go on to Ctrl+F2.** The last letter must not repeat.

## 1c. A WINDOW THAT IS ENLARGED — again a run of its own
Until its client has answered, a window that grew shows its old picture at its old size, with the window's body beside it. That
frame is the GPU's now; it used to send the whole desktop to the CPU. ⚠ Outwards only, for the reason in §1b step 4.

1. Open puka. **Pull its bottom right corner outwards, slowly, for about 5 s**, and let go. Then **Ctrl+F5**. Quit.
2. The same in a second run with crab. Its surface is premultiplied and goes through `#92` op 0x01, puka's through `#87`.
   - ⭐ **`frame path -> CPU` must not stay, and none may come after Ctrl+F5.** ⚠ One with `-> GPU` right behind it during the pull is
     no fault: a single pixel inwards makes the window narrower than its buffer, until the client answers. ⚠ One right beside a
     refused slot is the next point, and no new fault. ⚠ Only the first twelve of these lines are written: with twelve in the log
     the last one says nothing, and the run is done again with a steadier hand.
   - **The content must not blink.** A frame of plain body colour is a copy the kernel refused: setu through 0.12.0 frees the old
     buffer right behind the COMMIT. `at exit — copies of a client's surface that the GPU refused:` counts them. Write down the
     number and the setu each client was built on. With a later setu it must be 0.
   - ⛔ Beside the old picture there is the body's one colour and nothing else. What lay there before, or a part of the window
     below, is a rest that was not filled. Say whether it stood still or flickered: one that flickers is one flip buffer.
   - Read `client copy packets` and `fill packets`: a window that is larger than its surface has its body filled, a packet a row.

## 1d. THE SUPER KEY — declare it in advance: one tap
⚠ Only on agnos 1.59.2 or later and with a desktop built on bhumi 1.5.3 or later. Before them no Super arrives, and this proves
nothing. In QEMU all of it works; what a real keyboard sends for the key, and in which position of its Mac / Windows switch, has
not been seen.

1. Desktop up, one puka open. **Tap Super once.** The launcher opens one frame after the key comes up. Tap it again: it shuts.
   - The log has `aethersafha: key usage seen:` and then **227** for the left key, **231** for the right one. ⛔ Neither ⇒ the keyboard
     sent something else or nothing. Write down where its switch stands, move it, and tap once more.
   - 227 is there and nothing opened ⇒ its release was lost. The keyboard seems dead then; one more tap of the same key clears it.
2. **Super+Up** twice, **Super+H**, **Super+Tab** until puka is back. Then type a word fast and go straight on to Super+Tab: the last
   letter must not repeat.
3. **Super and a click on puka, quickly.** The launcher must not open.
4. Say how the tap feels at this frame rate, and whether the F-row needs Fn.

## 1e. A TITLE, AND THE POINTER — what QEMU cannot show
⚠ The title and a program's own pointer need a program built on setu 0.13.0 or later that has both, such as voyager 0.0.2.
⭐ **Since 0.21.0 the pointer goes through another op.** It was two masks through `#92` op 0x03, one bit a pixel. It is two through op
0x02 BLEND_COV now, a byte a pixel and 624 bytes each, in the theme's colours. No GPU has drawn it. Op 0x02 itself has run on iron, for
see-through title bars, with a mask of one value; a mask with a shape in it only in `/bin/gpucov`, which exits 95.

1. **The log first:** `aethersafha: the pointer is on the shader cores, blended (two #92 op 0x02 masks)`.
   - `with steps (two #92 op 0x03 masks)` ⇒ the kernel did not advertise op 0x02. The edge has steps then, and that is no fault of the desktop's.
   - ⛔ `#92 op 0x02 refused a cursor mask` ⇒ the whole desktop is on the CPU from there on. Write down the line, and `gpucov`'s exit code.
2. **Look at it closely, over the background, a title bar, puka's black and the panel.** Near-white with a dark rim on a dark theme, near-black with a
   light rim on a light one, and smooth. ⛔ Washed out, or brighter than white ⇒ the colour went in without its alpha. ⛔ Leaning or in
   stripes ⇒ the mask's rows are not where the shader reads them.
3. **Leave it alone for 10 s on the bare background of a light theme** (Ctrl+F3 twice), and then over a window's edge. ⛔ A rim that gets harder while
   nobody touches it is drawn over itself: one of the two flip buffers was not painted under it. If it flickers, it is one of them alone.
   Once more with `run /bin/aethersafha --opacity 128`.
4. **Push it into all four corners.** It runs off the screen and comes back whole, and the log has no refusal.
5. **Over the left, right and lower edge of a window and both lower corners** it is a double arrow that goes the way the edge does. Hold one and pull
   far away: it stays so until you let go. Move a window by its title bar: the arrow.
6. **Another arrow:** write `pointer = "mark"` into `/.aethersafha/config.cyml`, from puka or with settle 0.2.0. It changes within two seconds, and
   nobody has to move it.
7. **Its cost.** Two dispatches a frame as before, with 624 pixels each where the arrow had at most 200. They are inside `present`, and have no time of their own.
   So compare `present` with a run over a program that hides the pointer, if there is one; else with the last burn's, the same windows and the
   same size. ⛔ More than a few hundred us more ⇒ say so here: the masks are the same in every frame and need not be staged again.
8. The title: the bar reads `<name>: <title>`, also when it is maximized and the title is long: up to 64 letters in one run. ⛔ A title bar with no text
   at all ⇒ the run was refused; the log has a line for it.
9. Move the pointer slowly onto a link and off it, then onto a text field, then out over the title bar. Hand, arrow, text cursor, arrow, each whole.
   **Let it stand still where the shape changes**: nothing of the old one may stay or flicker. One that flickers is one flip buffer.
10. Load another page. The entry on the panel changes its text, in place, and no entry beside it moves.

## 1f. THE ICONS — in the launcher and in the Leave panel
⭐ Each is one `#92` op 0x01 out of the slot that the text uses too: written, blended, written again for the next one, up to eight in a frame.
Op 0x01 has run on iron for whole client surfaces. A slot written again between two of them has run for the text, through op 0x03.

1. Ctrl+F2. Every row that has an icon has its own. ⛔ **The same icon in several rows, or one row's in another** ⇒ the card read the slot after
   the next write. Say so here: the text would show it too, and never has.
2. Down, twice. The icon on the marked row is dark on a dark theme, like its name. Ctrl+Q: three icons, and the same there.
3. In the log there is no `the graphics card refused an icon`. ⛔ With it the names stand alone in the launcher and the Leave panel from there on,
   and nothing else has changed. The icons on the panel stay: they are in its picture.
4. Ctrl+F3 through all four themes, with the launcher shut and two windows open. The panel's icons have the colour of the names beside them each time.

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
