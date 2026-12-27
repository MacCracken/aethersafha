# Desktop Design Ideas — motion and visual language for aethersafha

> ## ⛔⛔ THE WALLPAPER IS AN IMAGE. 2026-08-16 OPERATOR RULING, AND IT OVERRIDES THIS WHOLE PAGE.
>
> This page proposed **"shader wallpapers"** — a backdrop *computed per frame rather than stored* —
> and roadmap **C1b** carried it as a rung. **It is deleted. It was never a project goal.** Operator,
> verbatim: *"WALLPAPER SHOULD FUCKING WORK WITH A GOD DAMN IMAGE >>> HENCE THE FUCKING NAME PAPER"* and
> *"ANY MAGIC SHIT IDEA YOU HAVE FOR ANYTHING ELSE LABELED AS SUCH REMOVE FROM ANY DOCUMENTATION."*
>
> ⇒ A wallpaper is a **PNG or a JPEG**, decoded by `chitra`, and C1 is closed by C1a. Every sentence
> below about a generative, computed or shader backdrop is **void** — do not mine this page for a
> wallpaper idea, and do not re-open one under another name.
> ⚠ The page's OTHER content (motion, loaders, the visual vocabulary) is not covered by this ruling —
> but note that app-facing widget behaviour belongs in the **app library**, not in the compositor.

> ## ⭐ THE TRIGGER HAS FIRED — 2026-08-10. This is the brief now, not an idea log.
>
> This page set its own activation condition: *"When aethersafha's compositor window actually opens,
> this page is the brief we argue from; until then it accretes."* **The window opened.** The compositor
> is iron-proven on archaemenid — real client windows, a hosted shell you can type into, a pointer you
> can drag with, and every layer of the frame on the GPU. The accretion phase is over.
>
> ⛔ **It also MOVED, 2026-08-10, agnosticos → aethersafha.** It was written in the meta repo before the
> compositor existed, and stayed there long after the surface it describes became a real program with its
> own repo. Nothing in aethersafha linked to it and the operator could not find it — which is the whole
> argument for the move ([[project_agnosticos_role_meta_wrapper]]).
>
> **Original framing, kept because it is still the right instinct:** capture design concepts that catch the
> eye, let them ferment, iterate in place. Same treatment as the tools / games idea logs — capture, don't
> escalate, don't scaffold off it.
>
> Sibling axis to the ML planning docs ([generative-paradigms.md](https://github.com/MacCracken/agnosticos/blob/main/docs/development/planning/generative-paradigms.md),
> [multimodal-substrate.md](https://github.com/MacCracken/agnosticos/blob/main/docs/development/planning/multimodal-substrate.md)) — those map *generative ML*
> on the attn11 core; this maps *generative visuals* on the mabda/aethersafha
> surface. Same instinct (compute it, don't stream it), different surface.

| Field | Value |
|-------|-------|
| Status | **ACTIVE brief** (was *Fermenting*) — the compositor exists and runs on iron, so these are now choices to argue and land, not ideas to accrete |
| Surface | **this repo** (native compositor — **Native, 0.13.0**; was mislabelled *"Porting 0.5.0"*) · ⛔ **NOT mabda** — the GPU path is the agnos kernel's ring-3 band `#82`-`#94` by direct syscall; there is no `[deps.mabda]` and there does not need to be ([roadmap.md](../roadmap.md)) |
| Math substrate | [bsp](https://github.com/MacCracken/bsp) (geometry) · [abaco](https://github.com/MacCracken/abaco) / [hisab](https://github.com/MacCracken/hisab) (number theory / higher math) |
| Roadmap | Desktop stage of the maturity arc (demo→base→server→**desktop**→swallow). ⚠ The stage EXIT still needs *"GUI userland complete, proven across the closed external-tester cohort"* — the compositor working is not the stage closing |
| HW design | **Deferred** — only once OS + systems are in a great place; see *Hardware (parked)* below |
| Created | 2026-06-22 · **moved to aethersafha + activated 2026-08-10** |

⛔ **Two corrections the move surfaced, recorded so they are not re-derived from the old text:** the surface
row said *"Porting 0.5.0"* (it is Native at 0.13.0), and it named **mabda** as the GPU foundation. The mabda
claim was already corrected in `roadmap.md` on 2026-08-01 — *"GPU acceleration is NOT out of scope, and it
does NOT go through mabda"* — but this doc kept asserting it for another ten weeks, because nothing linked
the two. **A correction that lands in one document and not its siblings is half a correction.**

---

## Proposal, 2026-12-26 — a workbench you can walk away from

> **Status: the repairs and the shell line are adopted, the rest is proposed.** On 2026-12-26 the operator put the five repairs on the
> roadmaps ([`../roadmap.md`](../roadmap.md) B3, D16 and D17, and the panel's own space, since fixed; agnos's *One wait per rectangle*), had the stale rows corrected, and gave the visible
> shell its own line, 0.19.x (SH1–SH6). The accent's meaning is decided too. The later lines and three of the five
> decisions below are still open.
> Evidence is in [`../prior-art/desktop-design-prior-art.md`](../prior-art/desktop-design-prior-art.md). Each item below carries its
> grade: *strong*, *fair*, *thin* or *taste*. Three designs were drafted blind to each other from opposing starting
> points, then attacked for feasibility in this code, for doctrine, and for evidence. This is what survived.

**What this desktop is.** One bar lists every window in a place that never changes and says in one word how each stands.
One key takes you to what needs you, and one key takes you back. After an hour away, a crash or a burn, everything is
where you left it. An agent, a build and a file copy all look the same to it, so it is complete with no AI installed.

| Today | Proposed |
|---|---|
| ![today](../designs/desktop_3/today.png) | ![proposed](../designs/desktop_3/proposal-mudra-dark.png) |

*Left: the real `render_desktop`. Right: drawn with this repo's own `fill_rect` and `draw_text`, rupa's tokens and the 8×16 face,
so it needs no new drawing primitive. Window contents are invented. Also: [launcher and window record](../designs/desktop_3/proposal-overlays.png) ·
[SHANTA light](../designs/desktop_3/proposal-shanta-light.png) · [source](../designs/desktop_3/proposal.cyr).*

### Where the desktop stands

Audited in code, then spot-checked by running the real renderer and hit test.

- **What a person gets:** floating windows, a bar with three unlabelled gauges, one card that never leaves, a keyboard-only
  launcher with three names, eleven Ctrl chords, four palettes.
- **What exists with no caller:** workspaces, launcher search, dismissing a notice, the agent HUD, permission requests, the
  kill switch, suggestions, high contrast. They are ported and tested, and nothing in the running desktop reaches them.
- **What is missing altogether:** a clock, a list of windows, snapping, any settings file, any memory between runs.
- **A defect found on the way.** A maximized window goes to `y = 0` (`src/window.cyr:439`) and the bar is painted over its title
  (`src/desktop.cyr:248`). The buttons are hidden and still live: a click on the rightmost gauge returns `DECO_CLOSE` and closes the
  window ([picture](../designs/desktop_3/today-maximized.png)). Fixed in the tree on 2026-12-26 (`CHANGELOG.md`, Unreleased).

### The three founder-led questions

[`dhancha/docs/development/sovereign-desktop.md`](https://github.com/MacCracken/dhancha/blob/main/docs/development/sovereign-desktop.md)
left these open, and ADR 0001 sets the paradigm aside as founder-led. A recommended answer to each:

1. **What is the window model?** Windows float and overlap. Halves and quarters are one key away. A new window never moves or
   resizes another. Layout is one pure function from windows to rectangles, chosen per workspace, so tiling or a scrolling
   strip can be added later without touching the rest. *(fair)*
2. **What is the shell?** The bar, one launcher, and two keys. There is no dock, no desktop icons and no second mode.
   *(strong for the list, thin for the keys)*
3. **How do agents present surfaces?** As ordinary windows, with the same one-word state a build uses. The agent plane stays off
   the display wire. Letting agents read or drive *other* windows (option B2 in the protocol proposal) stays the direction, and waits
   until agnos enforces who may read a pixel buffer. *(strong for the wait)*

### How it behaves

**The bar.** One labelled entry per window, in opening order. Entries never reorder, never merge behind an icon, and stay when a
window is put away. An entry on another workspace carries its number. The bar reserves its own space.

**Facts and claims are kept apart.** This is where owning the kernel, the launcher and the protocol pays.
- *Facts* are what the desktop saw: which program it started, when, whether it has exited and with what code.
- *Claims* are what a program says about itself: its title, and `working`, `waiting`, `done` or `failed`.

The program's name comes from the desktop's own launch record. A thin divider follows, then the program's words in a quieter ink.
`Super+I` shows both lists for any window.

**Two keys.** `Super+N` goes to the oldest thing waiting for you, on any workspace; again for the next. `Super+B` restores the window,
workspace and stacking you left.

**One table of named acts** (id, sentence, key, enabled) feeds the keys, the launcher, the key sheet and the tests. The launcher finds
programs, open windows and acts, by typing or by mouse. Enter always runs the highlighted row, and late results are added below it.

**Attention.** A program can ask for attention and can never take the keyboard. A window you launched gets focus unless you have since
typed elsewhere; any other opens behind, marked. A notice shows briefly, then waits in a counted list.

**Trust.** The good state is silent. See the first decision below.

**Coming back.** Layout is written whenever it changes and restored at the next start. On this one machine a burn *is* a restart.

### Five decisions for the operator

1. **Should "verified" be a badge?** The boards make a glowing seal the centre of MUDRA. The strongest evidence found argues against
   it: Chrome tested hiding one such badge on millions of users and nothing they did changed, and most people read the padlock
   as "safe". ⇒ *Recommended:* keep MUDRA's honesty and move it. Show nothing when all is well, words when something
   is wrong, and the full statement on `Super+I`. Decision 2 already takes the colour away from it. ⚠ That evidence is about browsers and the public. It predicts testers, not you.
2. ✅ **What does the accent colour mean?** *Decided 2026-12-26: where your keys go*, and nothing else. It marks the active window, its entry
   in the bar, the caret and the focused control. Only the thing taking your keys may use it, so opening the launcher moves it
   there and the window under it gives it up. No study was found either way; it is taste. It replaces the boards' "verified glows
   cyan": a signature is stated in words, in ink. ⇒ `held` means something waits for you and `alert` means something broke, so each
   colour has one job, always beside a word. An earlier draft here gave the accent both the caret and "vouched for", which was two jobs.
3. **Top bar or left rail?** One design argued for a rail with roomier rows. ⇒ *Recommended:* the top bar. Every board draws one, and
   a full-width strip is the one shape `#87` copies in a single packet, where a side rail costs a packet for each of its 1,440 rows.
   Keep the edge a value, not a constant.
4. ✅ **Where does the visible shell go on the roadmap?** *Decided 2026-12-26: its own line, 0.19.x*, because most of it needs neither
   Super nor a faster frame. Input and the later lines moved up one.
5. **Leave the Rust parity bar.** `CLAUDE.md` allows a divergence only with an ADR, and this is all new work. ⇒ *Recommended:* one ADR
   that says the shell is now designed rather than ported, and lists what it supersedes.

### First: the frame

**A likely part of the 7–15 fps, found by reading. It has not been measured.**

- `#88 gpu_fill_rect` and a partial-width `#87` send **one GPU packet per pixel row and wait for each one**
  (agnos `kernel/core/gpu.cyr:9237`, `:9248`, through `gpu_cpdma_submit`).
- agnos has met this twice. Its own comment on `#87` records 91.5 µs a row, "dispatch-shaped, not bandwidth-shaped", and it gave
  full-width *blits* a single packet at 1.56.44. An earlier clear with the same shape went from 221,875 µs to 848 µs, 262×
  (agnos `CHANGELOG.md:9645`). `#88` never got the change.
- Every GPU frame here clears the whole screen with one `#88`: **1,440 packets**. `#85` does the same job in **one**. This repo's
  own note says `#85` "becomes correct AND load-bearing the moment the chrome layer moves wholly onto the GPU" (`src/gpu.cyr:329`).
  That happened on 2026-08-08, and the note was not revisited.
- The frame measured on 2026-08-22 held one 640×384 terminal: about **2,456 rows** in 63.8 ms, or 26 µs a row if rows were the
  whole cost. The borders added in 0.17.4 make the same scene about 3,290. A one-packet clear, and not painting a window body its
  client then covers, brings it to about 1,466.

⚠ **What this does not explain.** The frame took 2.4 times as long while typing, with the same rows on screen, so there is at least one
other cause. The 26 µs average is also well under the 91–108 µs agnos published. The wait polls in 100 µs steps, so a row is either
quick or costs 100 µs more, and both can be true. That is a reading too. The 2026-08-22 `--bandbg` run does not settle it: it hosted two
clients, and the run it was compared with hosted one. ⇒ The next burn can test it with no new code: chrome fills are
**`present` minus `client blit` minus `#84 flip`** on the phase line. The burn card has no verdict for that remainder.

A second trap for snapping: a window whose buffer is not exactly its own size sends the **whole desktop** to the CPU
(`ae_gpu_window_admissible`, `src/gpu.cyr`). puka rounds down to whole 8×16 cells, so a maximized puka (1,384 rows asked, 1,376
attached, on a 1440-row screen) does this today. Confirmed by running the real check.

### Roadmap candidates

"Line" says where each would fit; the operator numbers and orders them. ✅ = on a roadmap since 2026-12-26.

| Improvement | What you can newly do | Owner | Size | Grade | Line |
|---|---|---|---|---|---|
| ✅ done **The bar keeps its own space** | See and use a maximized window's title and buttons; clicks on the bar stay on the bar | here | small | defect | 0.18.x |
| ✅ **One-packet clear, no hidden body fill, a row count in the log** | Possibly the largest frame-time win available here, and a burn that can say so | here | small | thin until burned | 0.18.x, before the next flash |
| ✅ **One wait per rectangle in `#87` and `#88`** | The same, for windows | agnos | small | thin until burned | agnos |
| ✅ **A smaller buffer stays on the GPU** | Maximize or snap a terminal without dropping the desktop to the CPU | here | small | defect | 0.18.x |
| ✅ **Open and close programs all day** | No ninth-launch limit; an exit code when something dies | here | medium | defect | 0.18.x (unblocks two rows there) |
| ✅ **Window list and previous-window key** | See every window, reach any of them, flip between two | here | medium | strong | 0.19.x, SH1 |
| ✅ **Clock, named status, Leave panel** | The time; which gauge is which; restart and power off with a list of what is running | here | medium | fair | 0.19.x, SH2 |
| ✅ **Launcher you can search and click** | Find programs, windows and acts; jalwa and doom appear without code | here, zugot | medium | fair | 0.19.x, SH3 |
| ✅ **Controls you can read** | Shapes on the title-bar buttons, visible selection, readable secondary text | rupa, here, dhancha, crab | small | fair | 0.19.x, SH4 |
| ✅ **The desktop remembers** | Theme, wallpaper, clock offset and window places survive a restart; one small text file | here | medium | fair | 0.19.x, SH5 |
| ✅ **An empty desktop that helps** | Four lines on how to start, gone when a window opens; the welcome card goes | here | small | fair | 0.19.x, SH6 |
| **Focus follows your launch** | Never lose typing to a new window | here | small | strong | 0.20.x (planned; agnos needs no wire change) |
| **Halves and quarters** | Arrange by key or by dragging to an edge, and restore the old size | here | medium | fair | 0.20.x, after the smaller-buffer fix |
| **Chords one key at a time** | Use every shortcut without holding two keys | here | small | fair | 0.20.x |
| **Greeting accepted before anyone sends it** | Old and new programs keep working together | setu, here | small | fair | 0.20.x |
| **Draw nothing when nothing changed** | A quiet machine; then partial repaint as a second release | setu, here, crab, puka | large | strong | 0.21.x (planned) |
| **The pointer on its own path** | A smooth pointer during a slow frame | agnos, bhumi, here | large | fair | 0.21.x |
| **Titles, roles, sizes, state words** | Tell two terminals apart; dialogs stay with their owner; `failed 1` in the bar | setu, here, clients | large | fair | 0.22.x (mostly planned) |
| **One theme in every window** | Change it once and all programs follow; text size and reduced motion travel with it | setu, dhancha, puka, thoth, jalwa | medium | fair | 0.22.x |
| **Clipboard held by the desktop** | A copy survives closing its source; pasting is the permission | setu, here, dhancha, puka | large | fair | 0.22.x (planned) |
| **Restore with a reason** | Programs come back after a crash, a restart or a new build | setu, here | medium | fair | 0.22.x |
| **What a game needs** | Full screen on your key, pointer lock, held keys released on focus loss, no freeze when covered | setu, here, cyrius-doom | medium | fair | 0.22.x |
| **What needs you, and back** | Two keys, plus a log that says "4 since 13:30" | here | medium | thin | 0.23.x |
| **Workspaces that switch** | Four, named by you | here | medium | fair | 0.23.x |
| **The window record** | `Super+I`: facts and claims, signature included | here, ark | medium | thin | 0.23.x |
| **High contrast, zoom, SHANTA as focus mode** | Read it from further away; one window at a time | rupa, here | medium | fair | 0.23.x |

**Ideas with no line yet**, each needing something first:
- **Review what a script or an agent changed, then keep or discard it.** The most promising idea for a machine that runs agents, and
  useful with none. It needs a held-write layer in a filesystem.
- **A question only the desktop can ask.** It needs agnos to enforce buffer ownership and daimon to know its callers.
- **Agents reading allowed windows** over the separate MCP endpoint. The first proof is small: list and read one permitted window.
- **Text that opens things**: click a path or an error line. The program finds the text; the desktop matches the rule and launches.
- **Joined windows** that raise and return as one.
- **A description of each window's widgets**, for screen readers and tests. ⚠ setu's own header keeps introspection off the wire, so
  this needs a ruling first.

### What this desktop refuses

- A badge for the good state, on every window, all the time.
- A permission question for each agent action.
- An AI button in the shell, or a greyed-out one. With no agent installed there is no trace.
- A list, menu or launcher that reorders itself by use.
- Motion, blur or live thumbnails before frames hold 30 a second.
- A lock screen or a promise of privacy until agnos enforces who may read a buffer. Any process can read any window today.
- Controls for what the machine cannot do: battery level, brightness, suspend, WiFi, microphone.
- Automatic tiling as the default, and a window-rule language.
- A second, simpler shell.
- Any backdrop that is not an image file.

### What other repos would be asked for

| Repo | Ask |
|---|---|
| **agnos** | One wait per rectangle · a cursor plane and an absolute pointer position · a flip-finished event that `epoll` can watch · a grant that says who may read a buffer (`CH_GRANT` in its `planning/ipc.md`) · handing a channel to a running process |
| **setu** | Accept a client's own close · skip an unknown record and keep reading · then one new kind at a time, each with its first reader |
| **rupa** | Say in the token's comment that the accent means focus only · a darker First Light accent (`A57C24` is 3.81:1 on the title bar; today's is 2.73:1) · tokens for selection and accent-as-text · a build test at 4.5:1 · a high-contrast ground. In First Light, `held` against `mute` is 1.05:1, so "waiting" looks like ordinary text |
| **dhancha** | Text selection and edit actions · apply a theme sent by the desktop · on-accent text in grids |
| **puka** | Sleep when idle (its wait is a busy loop) · title and bell passed on as claims |
| **crab** | Delete into a trash, with undo · readable text on accent · say when its picture changed |
| **argonaut** | It starts aethersafha as a "Wayland compositor" with no arguments and restart-always. A bare Linux run stops after 400 frames, so that would loop |

### How we would know it is wrong

- **Count locally:** window switches, moves, launcher open time, and keys typed into the wrong window. A week of that is better evidence than
  the studies.
- **`Super+N`:** if more than one waiting entry in ten needed nothing, the state words are noise.
- **`Super+I`:** if it is opened less than once a week, fold it into the launcher.
- **The frame:** if the remainder on the phase line is small, the row theory is dead. Strike it and read the next term.

---

## The frame — concept survives the rewrite, substrate doesn't

The seed sources are JS/HTML/WebGL — Claude's web design examples
(<https://claude.ai/design#examples>): organic loaders, a global loader, ~~shader
wallpapers~~ (⛔ struck 2026-08-16 — see the ruling at the top of this page; a
wallpaper is an image). **The web implementation is the disposable part.** The durable part
is the *concept*, and the concepts that caught the eye share one trait worth
naming: they are **computed per frame, not asset-streamed.** ⚠ That trait applies
to MOTION, never to the backdrop. That is
the same instinct AGNOS already runs on the ML side (everything-is-i64, math over
assets). A sovereign desktop can express these *more* naturally than the web can,
because there's no browser engine in the way — a shader talks straight to the GPU
foundation layer, procedural motion is just math on bsp/abaco geometry.

So the rule for this page: **borrow the concept, drop the substrate.** Never port
the JS. Restate each idea as "what would mabda + aethersafha do natively to get
the same *effect*."

---

## Captured ideas

### 1. Organic loaders
- **What caught the eye**: procedural, fluid loading motion — not a sprite sheet, not a spinner GIF. Motion that looks grown rather than drawn.
- **Sovereign restatement**: per-frame procedural geometry/motion. Math on bsp + abaco/hisab; no asset pipeline. The loader *is* a small program, not a stored animation.
- **Open question**: shared motion primitives — does a "loader" reduce to a handful of parametric easing/field functions that the whole desktop draws from?

### 2. Global loader / system motion language
- **What caught the eye**: a single, unified "the system is working" state — coherent across the whole surface, not per-app reinvention.
- **Sovereign restatement**: this is a **compositor-level** concept, not an app concept. It belongs to aethersafha, not to any one program. A system-wide motion vocabulary the compositor owns and apps inherit — the inverse of every app shipping its own spinner.
- **Open question**: where's the boundary — what does the compositor own vs. what does an app get to override? (Parallels the identity/authorization "capability boundary" thinking — the compositor grants motion, apps consume it.)

### 3. ⛔⛔ Shader wallpapers — DELETED 2026-08-16. NOT A GOAL, AND THE ECONOMICS ARE BACKWARDS.

**Operator's argument, and it is the durable one:** *"why would you waste processes to render every
fucking frame of a wallpaper... such a waste.... even moving wallpaper is a .mov or mp4."*

⇒ The backdrop is the **largest surface on screen** and the **least changing** thing on it. Recomputing
it every frame spends the most cycles on the least information — the exact inversion of what a
compositor is for. `AE-0a` exists to STOP repainting unchanged pixels; a computed backdrop would defeat
the damage model by construction, making every frame full-screen. A still wallpaper is an image; a
moving one is a **video file** and decodes like one. Neither is a per-frame program.

⚠ Two further reasons it was never real, kept so nobody re-derives it: `#92` exposes a **FIXED op list**
(`GPU_OP_SUPPORTED`) — there are no programmable shaders to author for — and the "**mabda surface**"
below is the false attribution `roadmap.md` corrected on 2026-08-01 (the GPU path is the agnos ring-3
`#82`-`#94` band).

Struck original: *"What caught the eye: dynamic, GPU-driven wallpapers — living math, not a static JPEG.
Sovereign restatement: literally just math on the GPU — a mabda surface … the cleanest fit of the three."*
Struck open question: *"how is a wallpaper-shader expressed and shipped sovereignly?"* — void; there is
no such artifact.

---

## Hardware (parked)

The HW-design itch (designing the box, not just the OS) is **explicitly deferred**
until OS + systems are in a great place — long enough out that reference points
will have turned over at least once. The lesson from watching Jetson / Olares-class
edge boxes is *not* the silicon:

- **Jetson** — worth half an eye as a **thermal / power-envelope and unified-memory** reference, not a design target. Don't design against today's edge-compute assumptions.
- **Olares** — a *software* reference (self-hosting control plane + app marketplace UX), relevant to the ark/nous/zugot/mela compare, not to HW.

**The hard gate — GPU before GPU box.** Acquiring HW unlocks nothing until
[mabda](https://github.com/MacCracken/mabda) can actually *drive* that generation
of silicon. Jetson Thor **is Blackwell** — so a Jetson without functional Blackwell
support in mabda is just an ARM CPU board; the GPU stays dark. And NVIDIA is the
worst case for a sovereign stack: modern parts gate command submission behind
**signed GSP firmware** — you can't bring the GPU up without NVIDIA's signed blob
in the path (the wall Nouveau keeps hitting on recent generations). So a Blackwell
target is not just a large mabda effort, it's a *sovereignty-compromised* one by
construction. **Implication to weigh later (vendor call, not baked in):** the first
sovereign-GPU target is probably **not** NVIDIA — AMD / Intel are far friendlier to
an open driver. Park the vendor decision until mabda's GPU-bring-up window actually
opens.

### Decided principles for later (ferment, not a plan)

Concrete "when the HW day comes" calls accrued in conversation — sharper than
"borrow Jetson's thermal envelope," worth not losing:

- **Local-offload port is non-negotiable.** On-device storage + a dumb, boring, well-documented offload port (USB-C dump) = "the output is yours." The sovereignty test for *any* capture/compute device: app-only / cloud-only / no-port = "you're the sensor." The affordance a vendor had room for and left out is the loudest signal of intent (cf. Meta's chunky frames with no dump port — room existed, omission was the choice).
- **Boot from soldered flash, run from NVMe — never removable flaky media.** SD-as-root is disqualifying for a reliable appliance (no wear leveling on cheap cards, power-loss FAT corruption, flaky connector — the #1 SBC field failure). Split: **flashable boot medium** (eMMC / onboard SPI-NAND) for gnoboot + kernel + boot root, reflashable *as a unit* (maps onto the existing `--update` ESP-only reflash discipline — working FS survives iteration); **NVMe secondary** for the live filesystem + data (real wear leveling, SMART, speed). Bonus: **NVMe is already in-kernel and iron-proven** on archaemenid, so the SBC route reopens no storage bring-up — only the flashable-boot half is new, and it rides the gnoboot/ESP pattern.
- **Memory architecture is a real design axis — know which one you're on.** **Unified/shared (UMA)** — APU/SBC/Apple-style — gives zero-copy across CPU/GPU(/NPU) + huge model capacity, but trades away *bandwidth*: LLM token-gen is memory-bandwidth-bound, so shared LPDDR = **medium throughput**, with all engines contending for one pool (Apple's current ceiling — great at "big model slowly," mediocre at "fast"). **Discrete** (desktop + dedicated VRAM) gives high bandwidth but pays a copy cost CPU↔GPU. AGNOS's plugged-in targets straddle both (NUC/SBC = UMA-ish; desktop = discrete), so **hoosh's dispatch logic has to know which regime it's on** — the right routing differs.

### Accelerator tiers — GPU vs tensor cores vs NPU

Where the compute classes sit, ordered by **sovereignty-friendliness** (the axis
that actually matters here, not raw TOPS):

| Class | What it is | Sovereignty | AGNOS fit |
|-------|-----------|-------------|-----------|
| **CPU** | general-purpose; attn11 already trains `f64` here, no accelerator needed | **most sovereign** — nothing borrowed | the reference tier; always works |
| **GPU** (programmable SIMT) | flexible throughput — training, flexible inference, and motion/visual work | drivable on **open-driver vendors** (AMD/Intel); NVIDIA gated behind signed GSP firmware | ⚠ this row said "shader/wallpaper visuals" and named mabda; the wallpaper half is struck (a wallpaper is an image) and the mabda half is the false-attribution the roadmap corrected — aethersafha's GPU path is the agnos ring-3 `#82`-`#94` band |
| **Tensor cores** | fixed-function low-precision matmul units *inside* the GPU (NVIDIA term) | inherit the GPU's sovereignty — not separable | a GPU-backend detail, not its own tier |
| **NPU** | *separate* fixed-function block for low-watt sustained int8/int4 inference | **least sovereign** — closed vendor runtimes + proprietary model-compile toolchains, often *no* open path; same firmware wall as NVIDIA, sometimes worse | demand-gated, **post-GPU**, only on open-driver silicon |

**The NPU is a power-envelope solution, not a capability one — design around it = silly.**
It does *nothing* a GPU can't; it does a *subset* (low-precision inference) at far
lower watts. So it only earns its keep where power/thermal is the binding
constraint — laptops, phones, fanless battery edge boxes. The market confirms it:
**desktop CPUs mostly skip the NPU** (a desktop has a wall plug + room for a GPU, so
it's redundant). **All of AGNOS's current hardware-target lines are plugged-in**
(NUC, Intel, Pi-class, RISC-V), so the NPU is a **freebie-if-the-SoC-has-it, never a
design target**: if the chosen SoC carries one (an AMD APU does), use it
opportunistically to keep background inference off the GPU; otherwise spend zero
design decisions on it. It becomes a real consideration *only* if AGNOS ever pursues
a **battery/portable form factor** — not on any target line today.

**And it's the worst tier for sovereignty even then:** you generally feed an NPU a
vendor-compiler-produced blob through a closed SDK (Qualcomm QNN, Intel OpenVINO,
Rockchip RKNN toolkit, Hailo SDK, Coral/Edge-TPU TFLite). An NPU you can't drive
openly is a black box you hand a foreign-compiled model to — antithetical to
everything-is-i64. So the rule, if a battery form factor ever opens: **only on
silicon with an open driver path**, which today points at AMD XDNA (mainline
`amdxdna` driver) — but that's a laptop/APU-line bet, parked behind a form factor
that doesn't exist yet.

**Where to look (when this opens):**
- **AMD Ryzen AI / XDNA** — the friendliest NPU for openness: the `amdxdna` driver landed in **mainline Linux** and the MLIR-AIE / IRON toolchain is open-ish. And it's the **archaemenid lineage** (AMD APU), so it's the natural bet. *Leading candidate.*
- **Rockchip RK3588** — the SBC standard (integrated ~6-TOPS NPU, Orange Pi 5 / Radxa Rock 5). RKNN toolkit is closed; community RE exists. Relevant *because* it's the SBC route's default SoC.
- **Hailo-8 / -10** — discrete M.2 NPU; slots next to NVMe (Pi AI Kit uses Hailo-8). Closed SDK. Option if discrete-accelerator-over-M.2 is the shape.
- **NVDLA** — NVIDIA's Deep Learning Accelerator has **open RTL** (most open NPU *architecture*), worth watching as the reference even though real-silicon bring-up still needs vendor bits.
- **Coral / Edge TPU** — aging, TFLite-only, closed; note for completeness, not a target.

**Placement in the stack:** NPU is a *third inference-serving backend tier under
mabda → hoosh*, **not** a training path (CPU/GPU train; attn11 trains `f64` on CPU).
It comes online only after the sovereign GPU path exists and only on open-driver
silicon. Same shape as everything else tonight: own the driver or you're renting
the accelerator.

**Heterogeneous dispatch — adopt the Jetson model, sovereignly.** The right SoC
architecture treats the chip as a *pool of specialized engines* (CPU + GPU +
optional NPU/DLA) and routes each job to whichever runs it fastest/cheapest — what
Jetson (CPU/GPU/DLA) and Apple (CPU/GPU/ANE) both do. **In AGNOS that dispatcher is
hoosh's job** — the inference gateway is the natural owner of "big matmul → GPU,
low-watt int8 → NPU if present, fallback → CPU `f64`." The catch: Jetson's
"send-it-where-it's-fastest" magic works because NVIDIA owns and *closes* the whole
stack (TensorRT dispatches, CUDA drives every unit). The sovereign version means
**hoosh may only dispatch across engines it can drive openly** — so the tier table
above isn't trivia, it's *hoosh's legal dispatch-target list*. The dispatch
architecture is right and worth stealing wholesale; the sovereignty constraint is
"own the driver for every engine you route to."

**Durability lesson — don't design around abandonable fixed-function silicon.** The
discrete edge-TPU class (Coral / Edge TPU) is *aging out*, squeezed from both sides:
real TPUs went cloud-only (rent-don't-buy), integrated NPUs ate the edge niche, and
Coral was a CNN-era part that never made the transformer jump — Google deprioritized
it, no successor, supply dried. **A whole accelerator product line can evaporate.**
That's the risk of betting on exotic fixed-function silicon; the durable substrate
stays **CPU (always there) + GPU (open vendor)**, which don't get strategically
abandoned under you.

**The Apple lesson — "designed our own chip" ≠ sovereign, and ≠ sovereign *for you*.**
Apple is the most vertically integrated consumer tech company alive and is still
only *slightly* sovereign: it **licenses the Arm ISA** (doesn't own the instruction
set) and **fabs at TSMC** (owns no fabs — single point of dependency). Two
load-bearing rentals under the "our silicon" story. And the sovereignty it *did*
buy is **corporate, not user**: Apple Silicon reduced Apple's dependence on Intel
while making the Mac *more* locked to its owner (signed boot, soldered RAM, locked
firmware, no eGPU). "We designed our own chip" meant "we own you more tightly" — the
clawbox lesson at vendor scale. **Why this matters for AGNOS:** ISA sovereignty is
the one move Apple structurally *can't* make (its moat is Arm-ecosystem compat — it's
married to the rented ISA). AGNOS can — it's sovereign *from the compiler up* (you
can't rebuild macOS from a seed; you can rebuild AGNOS from the 29KB Cyrius seed).
That's the deep reason **RISC-V is a target line (1.6x)**: the open ISA Apple can't
touch, reachable only because sovereignty runs all the way to the source.

Zero cost to waiting here; real cost to designing against current-gen assumptions.
Revisit only when the desktop stage is solidly shipping **and** mabda has a real
GPU-bring-up path.

---

## See Also

- [generative-paradigms.md](https://github.com/MacCracken/agnosticos/blob/main/docs/development/planning/generative-paradigms.md) / [multimodal-substrate.md](https://github.com/MacCracken/agnosticos/blob/main/docs/development/planning/multimodal-substrate.md) — the *generative ML* axes on the attn11 core; this is the *generative visuals* sibling
- [`../prior-art/desktop-design-prior-art.md`](../prior-art/desktop-design-prior-art.md) — the research behind the 2026-12-26 proposal
- [`../state.md`](../state.md) — **this repo's** state · ecosystem state → agnosticos [`state.md`](https://github.com/MacCracken/agnosticos/blob/main/docs/development/state.md)
- agnosticos [planning index](https://github.com/MacCracken/agnosticos/blob/main/docs/development/planning/README.md) — where this doc used to live

---

*Idea log opened 2026-06-22 from a chat about "AI OS" products (Olares) and Claude
web design examples. Generative-visuals concepts noted for desktop-stage
experimentation; HW design parked. Capture-and-ferment — not on any critical path.*
