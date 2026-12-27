# Desktop design — prior art and where desktop use is heading

> **What this is.** Research for the desktop design brief ([`../planning/desktop-design-ideas.md`](../planning/desktop-design-ideas.md)):
> how desktops have been designed, what is shipping in 2026, and which future styles have evidence behind them.
> It records what others did and measured. What *we* should do about it is in the brief.
>
> **How it was made, 2026-12-26.** Eight research passes produced 145 findings and 79 recorded failures. A second set
> of readers then opened every source again and tried to refute each entry. Of the 224 entries, 98 stood as written, 76
> needed a corrected figure or condition, and 50 claimed more than their source did. This page uses the corrected
> wording. The usual fault was not a wrong number. It was a sentence around the number that said too much.
>
> **The limit that applies to everything here.** Almost nothing was tested on one expert at one large panel. The
> studies used office staff, students, novices or self-selected Linux users. Treat every threshold as a starting value
> to check on our own desktop. A few local counters will be better evidence than any of this within weeks.

**Grades.** *Strong*: a controlled study or large measurement that other evidence agrees with. *Fair*: one good study, or
the same behaviour shipped by several independent projects. *Thin*: one small study, a developer's account, or an
inference. *Taste*: no evidence either way was found.

## The short version

1. **The core has not changed in forty years.** Overlapping windows, a list of what is open, one visible place to start
   things, a few workspaces, folders plus search. Most attempts to replace that core were withdrawn or became a feature
   inside it.
2. **What is hidden gets lost.** Windows 95's own testing found that the problem was windows not being visible at all
   times. Every later desktop that hid running windows or commands saw people put them back.
3. **Switching matters more than arranging.** In the best log available, people switched between open windows about 150
   times a day and moved one about 8 times.
4. **Low latency beats looks.** Drag lag is noticed at about 55–60 ms. At 7–15 fps a single frame already takes 67–143 ms.
5. **A permanent "verified" badge does not work.** Chrome removed two after testing them on a very large scale.
   Mark the exception, not the good state.
6. **Asking permission for every action does not protect anyone.** People approve almost everything. Limits enforced
   below the desktop, and one reviewable set of changes, have better support.
7. **Agents belong in ordinary windows, with one queue of things waiting for you.** The leading coding tools moved this
   way in 2026. Few people run more than about four agents at once.
8. **The proposed successors to the desktop have mostly become screens for it.** Headsets are shrinking, display glasses
   act as monitors, and phones that turn into PCs rebuilt the taskbar.
9. **Declared facts are cheap in a young protocol and very expensive later.** Role, parent, size range, stable identity
   and restart reason took Wayland years to add.

---

## 1. Where the paradigms went

| Idea | What became of it | Grade |
|---|---|---|
| **Desktop metaphor** (Xerox Star, 1981) | Survived as overlapping windows. Star first forced application windows to tile, because users spent so long adjusting them; its successor made overlap the default. The Star team's own regret was performance: set goals, and cut features that miss them. | Thin |
| **Taskbar** (Windows 95) | Survived. The first design, better-looking minimised icons, left users with "almost exactly the same amount of trouble as with Windows 3.1". One always-visible entry per window fixed it. 64 test phases, 560 people. | Strong |
| **A separate simple shell for beginners** (Windows 95 prototype) | Dropped, although it tested well at first. One missing function forced people out of it, and what they learned did not carry over. | Fair |
| **Spatial filing** (classic Mac Finder, GNOME 2.6) | Died. In a 1986 study, finding things by place alone matched finding them by name at first, then fell off much faster as items were added. GNOME reversed its spatial default in 2009. | Fair |
| **Rooms** (1986) | Survived as virtual desktops. Its useful extra, that size and position belong to the pair (workspace, window), is still a good data model. | Thin |
| **Zoomable desktop** (Pad++) | Never arrived; its co-creator said so in 2011. What lives on is one brief zoom-out: the overview. In one test 80 % preferred having an overview, although it slowed them on one of two maps. | Fair |
| **Time as the desktop** (Lifestreams 1997, Windows Timeline) | Tested on six people. Timeline was removed in Windows 11. Time works as a *view*: recent items, a log. | Thin |
| **Stop and resume a whole activity** (KDE Activities) | That half was removed in Plasma 6.5 (October 2025): "inconsistent and unpredictable which is a state worse than not existing". It needed cooperation from every app. | Fair |
| **One shell for touch and desktop** (Windows 8, Unity 8) | Both reversed. In a 12-person test of Windows 8, people often forgot hidden commands even when they needed them. | Fair |
| **Live queries and file attributes** (BeOS) | Alive in Haiku. It worked only once the index lived inside the filesystem's own transactions. One of its designers also said it was "really underutilized". | Thin |

**Usage share alone does not tell you what to cut.** Microsoft cited an 11 % drop in Start menu opens when it removed the
menu, then brought it back. Windows 11 launched with the taskbar fixed to the bottom, and the option to move it returned
in August–September 2026 as "one of the most requested features". Ask what the people who use a thing would do without it.

## 2. Windows and switching

- **Switching dominates.** A three-week log of 25 people (Windows XP and Vista, published 2011) shows single-monitor users
  switching between open windows about 150 times a day, moving one 8.3 times and resizing one 3.6 times. 57 % of
  switches went to the previous window. *Fair*: one researcher, old systems, all from one university.
- **A fixed entry beats a cycling list.** With targets spread evenly over 15 windows, Alt+Tab averaged 2.1 s and a taskbar
  button 1.1 s. Going back to the *previous* window by keyboard took 0.9 s. So build two things: an instant toggle to the
  last window, and a list whose entries stay put. *Fair* (12 people).
- **Collapsing windows behind one icon costs time.** Thumbnails, the extra step for apps with several windows, took 2.1 s
  with 5.8 % errors, against 0.8 % for plain buttons. *Fair.*
- **Most windows are short-lived.** Of 143 distinct windows a day, only 59 were left after dialogs and pop-ups were
  removed, and 55 % of those were never revisited. A new window should therefore change nothing already on screen. *Fair.*
- **Is tiling faster? Thin and mixed.** The newest study claiming it (38 % less time) had five participants using the
  author's own prototype. An older one found 35 novices faster with fixed tiles in one robot-control task. Not enough to
  set a default.
- **Manual groups have better support.** Haiku's *Stack & Tile*, on an ordinary floating desktop, cut the time to bring
  up a task's windows from 11–18 s to 4–8 s. Setup took 14–29 s, so a group pays off only if it is reused. *Fair*: 30 people,
  half of them from the Haiku community, tested by the feature's authors.
- **Scrolling tiling** (niri; in Hyprland's core since February 2026) is the fastest-growing style among enthusiasts. Losing
  track of off-screen windows is a recurring complaint. No study was found. Its first principle travels well: *opening a
  window should not affect the sizes of any existing windows.*
- **Workspaces are for some people.** Twelve of 20 regular users interviewed kept very consistent places for their
  windows, typically across about four desktops. The desktop has to be complete on one. *Thin.*
- **The hard cases are protocol problems.** Tilers keep misjudging dialogs because apps never declare them: COSMIC
  stopped hiding modal dialogs behind other windows only in October 2026. KDE has been criticised both for obeying an
  app's minimum size and for ignoring it. GNOME says its mosaic layout waits on size information that apps do not give.
  *Fair*, and the clearest opening for a new protocol.
- **Drawing and hit-testing must share one shape.** macOS 26 rounded its window corners and kept a square resize zone, so
  about 75 % of the zone lay outside the window. A fix was announced, withdrawn, then shipped in 26.4. *Strong.*

## 3. Command surfaces

- **A searchable command line beats menus and loses to known shortcuts and visible buttons.** Twelve students, one
  session, 2010. No study of a modern system-wide palette was found. *Thin*: keep the palette beside visible controls,
  never in place of them.
- **Flat, fixed layouts win when the next command would be behind another tab or menu**: 1.57 s against 2.11 s for the
  Ribbon and 2.40 s for menus. *Fair* (18 people).
- **Printing the shortcut beside a menu item barely teaches it.** Hotkey use was 29 % with labels alone and 67 % when the
  key was also spoken, and half of the label-only group never used one. Teach at the moment of use. *Fair* (42 people).
- **A hidden palette is judged by the people who never found it.** GitHub announced the end of its command palette for low
  use in July 2025, paused about five days later after complaints, and shipped a rebuilt one to everyone in December 2026.
- **What turns a launcher into a primary surface** (synthesis, *thin*): one registry that covers every command, typed
  arguments, a fixed and written matching rule, results that never jump under the cursor, and a visible button that
  opens it.
- **Text that acts.** Plan 9's plumber sends a piece of clicked text through user-editable rules to the right program. No
  user study exists, but the mechanism is small. File names and terminal output can be hostile, so rules should never run
  text as a command.
- **The keyboard-first setup with the most momentum moved back toward visible controls.** During 2026 Omarchy replaced its
  Wi-Fi, Bluetooth and audio terminal programs with panels, then added floating workspaces with title bars, then a dock.

## 4. Visual language: what is measured and what is taste

| Decision | What is known | Grade |
|---|---|---|
| **Dark or light** | Proofreading is better with dark text on light, and the gap grows as text shrinks. The cause appears to be how bright the screen is overall. Dark mode is a preference, not a health feature. | Strong |
| **Weak button cues** | People took 22 % longer to find targets on pages whose controls did not look like controls (71 people). Give every control a border, a fill step or an underline that is always there. | Fair |
| **Contrast** | WCAG's 4.5:1 is the working baseline. WCAG 3 has not chosen a formula. | Strong, as a rule |
| **Transparency** | A text surface up to 50 % see-through cost nothing measurable; 75 % and more did (10 people, 1996). Fade the surface, never the letters. | Thin |
| **Monospace** | Times was about 5 % faster to read than Courier at comfortable sizes. An all-mono interface is defensible. | Fair |
| **Animation** | It helps people track where an object went (24 people, 1.25 s animations). Staggered starts did not help. | Fair |
| **Flat, dimensional, rounded, retro, brutalist** | No performance difference that survives scrutiny. | Taste |
| **Which colour marks the active window** | No study was found. | Taste |

**Glass is the cautionary tale of 2025–26.** Apple shipped Liquid Glass in September 2025, added a tinted option within
weeks, and gave macOS 27 a system-wide opacity slider a year later. It also withdrew the icons it had put on nearly every
menu item. The part worth keeping is that contrast has to be right in the *default* theme.

**Motion needs frames first.** A 200 ms transition is three frames at 15 fps. The 1993 paper on animated interfaces
already asked for 20–30 fps and warned that slower motion is "distracting and perhaps disturbing".

## 5. Attention and trust

### Badges for the good state

This matters here because the MUDRA theme is built on a visible seal.

- **Hiding Chrome's company-name badge changed nothing people did.** Navigation, form and card-entry measures all stayed
  the same, with millions of clients in each arm for two weeks in January 2019. *Strong.*
- **The padlock was misread by 89 % of 1,880 people surveyed.** Most often they took it to mean the site itself was safe.
  It did raise stated willingness to buy, which is the problem: it reassured people about something it did not vouch for.
  *Strong.* Chrome's stated reason for removing it was that security should be the default state.
- **A valid signature says who signed, not that the thing is harmless.** One study found 189 malware samples with correct
  signatures. *Strong.*
- **People read a problem with the signature as a problem with the content.** "Not checked", "unknown signer" and
  "altered" need different words, and only the last deserves an alarm. *Fair.*
- **A trusted label beside untrusted content is ignored.** 61 % never noticed one in a small online test. *Thin.*

⚠ This is evidence about browsers, social media and the general public. No test of a desktop shell was found, and today's
only user knows exactly what the seal means. It predicts how testers and the public will behave, not how the operator will.

### Prompts and permission

- **Prompts get approved.** Home administrators approved 89–91 % of Vista's elevation prompts, and in one lab study 13 %
  could say why they had been asked. Microsoft concluded that the benefit falls as prompts multiply. *Strong.*
- **Let the user's own act be the grant.** Choosing a file in the system's picker *is* permission for that file. A paper
  analysis found this would have prevented 82 % of the relevant Chrome bugs and 96 % of the Firefox ones. The way it fails
  is the escape hatch: 27.6 % of the Flatpak apps studied (2020 data) held access to the whole filesystem. *Fair.*
- **For the few irreversible acts, make people act on the object.** Designs that held people at the critical field were
  noticed immediately 44–74 % of the time, against at most 20 % for ordinary ones. That still misses a lot. *Fair.*
- **Focus and keystrokes need an owner.** GNOME's default still lets most new windows take the keyboard, which its own
  developers called a way round their protection (2024). On both large Linux compositors, any unsandboxed process can
  claim the screen reader's bus name, when no reader is running, and receive every keystroke. *Strong.*

### Interruptions

- Work windows that were less than a quarter visible were linked with slower returns than windows mostly in view (27
  people, 2007). Do not cover what someone was doing. *Thin.*
- Three notification batches a day improved attention and mood in one phone trial, and also raised the fear of missing
  something. A one-week trial of switching notifications off found almost no change. *Fair.* No strong default follows:
  hold notices, show how many, never discard them.
- Continuous motion beside a task cost more than motion in steps, with the same recall. *Fair.* Nothing at the edge of the
  screen should animate all the time.
- **People act on a log when a count is pushed to them.** Use of a permission manager dropped after the first days, and
  nudges prompted most of the later reviews (23 people). *Thin.*

### Accessibility

- The model to study is **push**: apps attach a description of their widgets to each update, and the compositor passes it on
  and decides focus. GNOME's prototype of this (Newton, 2024) worked. It has not landed upstream, and very large documents
  are its open problem.
- niri, a small compositor, reached what it calls basic screen-reader support in 2025.
- Things that need no speech engine: full keyboard access, a focus mark that stays visible, whole-screen zoom, a real
  high-contrast theme, one reduced-motion switch, and a way to press a chord one key at a time.

## 6. Agents on the desktop

**What shipped, and what happened to it**

- **Windows** built the walls first: containers for agents became generally available in October 2026. The visible agent
  desktop announced in 2025 was still documented as an off-by-default preview. In March 2026 Microsoft promised to reduce
  "unnecessary Copilot entry points".
- **Two products that were nothing but AI ended within about ten months of launch.** Humane's pin failed. OpenAI's Atlas
  browser was folded into its main app.
- **Off switches that shipped in 2026:** Firefox added one setting that blocks present and future AI features. Ubuntu's
  first AI feature is opt-in and local.
- **Coding tools converged on one window with a list of sessions** — Codex, Cursor 3, Claude Code desktop, Zed, and VS
  Code's agents window. None uses one desktop window per agent. ⇒ The session list belongs to the *agent app*. What a
  desktop can add is an honest title and one state per window.

**What the human evidence says**

| Question | Finding | Grade |
|---|---|---|
| Does approving each action protect people? | In a test run by a vendor that sells the alternative, paid testers refused 13.6 % of clearly dangerous commands: about 17 % early in a session, about 5 % after 50 prompts. | Fair; agrees with Vista |
| Does a plan first help? | Problem actions occurred in 58 % of sessions with a plan and 85 % without. Mostly the plan steered the agent; people seldom caught problems in it. | Fair (48 people) |
| Can people stop a bad action as it happens? | They blocked 21 % of them. A live view is for understanding, not prevention. | Fair |
| Is one reviewable change set better? | Holding file changes back and reviewing them together let an agent undo its own damage in 8 of 11 test tasks and held the other 3. The review itself is extra work and was not counted. | Thin (systems test, no users) |
| How many agents do people run? | Two to four; three was most common, among 14 interviewed at one research organisation. | Thin |
| Are screen-reading agents safe? | On 50 tasks chosen to be hard, attacks succeeded against 10–83 % depending on the agent. Assume any agent that can read a window can be taken over by what is in it. | Strong |
| Do interfaces that guess and rearrange help? | Perfect automatic highlighting slowed learning: once it was removed, people were about twice as slow, and caught up only after eight rounds. | Fair (90 people) |

## 7. What users feel

- **Average latency matters most.** Going from about 50 to 150 ms raised mouse selection time from 0.66 s to 0.93 s. Making
  the latency *uneven* cost far less. *Strong* (32 people, 2026).
- **Thresholds.** Dragging lag is noticed at about 55–60 ms, tapping at about 96 ms. The famous 1–10 ms figures are for
  touching a screen directly. *Fair.*
- **Frame rate.** A review of more than 50 studies supports about 15 Hz as the point below which many tasks suffer. A 30 fps gate for
  animation is an engineering choice, not a measured threshold.
- **Typing.** Copying text at 200 ms of lag was not significantly slower. *Correcting* it was: 46.5 s against 38.9 s. Test a
  terminal with cursor movement and backspace, not raw typing. *Fair* (31 people).
- **The pointer should not wait for the frame.** KWin's stayed smooth with the scene held to 3–4 fps, once it moved on its
  own path. *Thin* (a developer's demonstration), but a consistent design choice.
- **Draw only what changed.** Firefox cut the processor power of a blinking caret from 7.4 W to 1.6 W this way. *Fair.*
- **Do not copy pixels the GPU can read in place.** Removing copies of CPU-drawn buffers took KWin from 80–90 % of a core to
  20 % while scrolling one app. *Thin* (one laptop, one app).
- **Overlay planes come last.** KWin turned them on by default for Intel in 6.7 and off again in 6.8.4, over flicker.
- **Restore belongs in the protocol.** The Wayland protocol for it was proposed in February 2020, merged in March 2026, and
  is still marked as in testing. The compositor owns geometry, the app owns its document, and a restart says why: *launch*,
  *recover* or *session restore*. *Strong.*

## 8. Future styles, by strength of evidence

| Style | State at the end of 2026 | What transfers to a keyboard-and-mouse desktop |
|---|---|---|
| **Conventional desktop, refined** | 1.6 billion monthly Windows devices, by Microsoft's count. UK personal computer time is small and slowly falling. The PC is where people go to *make* things. | This is the base. Design for files, terminals, editors, long sessions. |
| **Agent as a co-worker in a window** | The leading coding tools rebuilt around this in 2026. | One state per window, one queue, honest titles. No fleet dashboard. |
| **Command surface as front door** | Spotlight gained actions with typed slots in macOS 26. Launchers merged with command palettes. | One table of named acts behind keys, search, menus and scripts. |
| **Scrolling and dynamic tiling** | Growing quickly from a small base: niri went from 0.6 % to 8.2 % of reporting Arch systems in two years. | Keep layout a replaceable policy, one per workspace. Ship floating first. |
| **Full-screen session beside a desktop** (SteamOS) | SteamOS was 0.9 % of surveyed Steam users in November 2026. | Full screen as a *window state* that skips compositing, with one key that always leaves. |
| **Staged work** (review, then keep or discard) | Appearing in agent tools and research filesystems. | Worth having for scripts and bulk file work with no AI at all. Needs filesystem support. |
| **Sandboxed apps, file picker as permission** | Flatpak portals, Sculpt OS. | Cheap while there are four apps. Very hard to tighten later. |
| **Malleable software** | Research; Ink & Switch made its first public release in July 2026. | Take the slope: name a command, save it, chain it. |
| **Phone as PC** | Standard on Android since March 2026. No current usage figures are published. | It rebuilt the taskbar and title bars: a vote for the conventional shell. |
| **Spatial headsets** | Mixed-reality shipments fell 53.5 % year on year in Q3 2026. A week of working in VR raised task load by about 35 % against a monitor. | Nothing. Display glasses are external monitors, so handle outputs properly. |
| **Voice** | In a study of 919 programming students prompting an AI, 88.5 % used only text. | One text-input path that dictation, input methods and accessibility can all use. |
| **Gaze, mid-air gestures, e-ink, folding PCs** | No evidence of use for general desktop work. | Nothing now. Accept any pointer source as input. |

## 9. How small desktops gained users or stalled

- **Daily use is blocked by drivers and the browser, not the shell.** In Haiku's own thread asking what stops people using it
  as their main system, drivers came up from 22 of 53 people, the browser from 17, compatibility from 14. One named the
  user interface. (A keyword count of a self-selected thread.)
- niri and Hyprland grew quickly because Linux had already given them drivers, a browser and every app. A whole new system
  does not get that.
- Haiku got Firefox by translating Wayland calls inside the client, without running a Wayland server.
- helloSystem, whose promise was mainly its interface, has shipped no build since February 2024.

⇒ A new shell will not decide whether testers stay. A test group should get tasks that need no browser, and be told so.

## 10. Cheap now, expensive later

What an owner of the protocol can settle with a handful of clients, and what it cost others to add afterwards.

| Fact on the wire | Why it matters | What it cost elsewhere |
|---|---|---|
| Role, and a parent for every dialog | Dialogs stay above their owner and never enter a layout | Tilers still guess in 2026 |
| Minimum, useful maximum, and resize step | Snapping and tiling without broken windows | GNOME's mosaic is still waiting for it |
| A stable window name and a restart reason | Restore after a crash or a reboot | Six years in Wayland |
| An input serial on keys and clicks | Only a real key or click can move focus, paste or go full screen | GNOME still cannot switch its strict mode on |
| "Changed" as an explicit signal, with rectangles | Draw only what changed | Every mature compositor has it |
| Physical pixels on the wire | No blurry or one-pixel-off scaling | KWin's developer blames integer *logical* sizes for most of its decoration bugs |
| Keys and text as two different events | Shortcuts and games need keys, fields need text | Wayland text input: the repair began in 2018 and was still unmerged in early 2026 |
| Clipboard held by the compositor | A copy survives its source closing | Reported against GNOME in 2015, still reported in 2026 |
| A "hidden" state and a slow tick | A covered game does not freeze | SDL was asked to back out of Wayland over this in 2024 |

Reserving a number is cheap. Defining the behaviour behind it is not. Fields frozen before anything uses them have a poor
record, so each should land with its first reader.

## 11. Starting values

| Quantity | Start with | From |
|---|---|---|
| Key or click to visible result | under 90 ms | §7 |
| Drag, end to end | under 50 ms | §7 |
| Launcher key to first frame | about 100 ms | Microsoft's own figure for its Run dialog; an inference |
| Window-list entries to fit without collapsing | 12–16 | Microsoft's 2008 telemetry (up to 14 windows covered almost 90 % of sessions) |
| Agents to make comfortable | 3, not hard-coded | §6 |
| Text contrast | 4.5:1, tested in the build | §4 |
| Permission questions per session | near zero; more than two annoys | Microsoft's threshold |
| Animation gate | 30 fps sustained, then 60 | an engineering choice |

**On this machine's panel.** archaemenid's display reports 710 × 400 mm at 2560×1440: 32 inches, about 92 ppi. The 8×16
face's capitals are about 10 px, or 2.8 mm: 0.27° at 60 cm and 0.23° at 70 cm. That is inside the range where dark-on-light
helps, near its small end. It is readable, not generous.

## 12. What nobody seems to have tested

- Which cue for the active window prevents typing into the wrong one.
- Scrolling tiling, in any controlled way.
- Whether restoring a layout after a restart saves time.
- Whether owner labels or coloured frames (Qubes) change what users decide.
- How a person should lay out agent windows on one screen.
- An approval sheet, checked by swapping in a wrong object and seeing whether it is caught.

The first and the last could be run on our own desktop.

---

## Sources

Primary sources, opened during the check unless marked *(abstract)*.

**Windows, switching, history** —
[Sullivan, Windows 95 case study, CHI 96](https://chi1996.acm.org/proceedings/desbrief/Sullivan/kds_txt.html) ·
[Tak, window switching thesis, 2011](https://publications.tno.nl/publication/100746/rHFrfg/tak-2011-understanding.pdf) ·
[Zeidler et al., Stack & Tile, 2013](https://www.cs.auckland.ac.nz/~christof/publications/ZeidlerEtAl2013-StackAndTile.pdf) ·
[Chouhan, dynamic tiling, 2025](https://arxiv.org/pdf/2511.17516) ·
[Ringel, virtual desktops, CHI 2003](https://www.microsoft.com/en-us/research/wp-content/uploads/2016/10/vmon.pdf) ·
[Card & Henderson, Rooms, 1987](https://www.interruptions.net/literature/Card-CHIGI87-p53-card.pdf) ·
[Johnson et al., The Xerox Star: a retrospective, 1989](https://guidebookgallery.org/articles/thexeroxstararetrospective) ·
[Jones & Dumais, spatial filing, 1986 *(abstract)*](https://doi.org/10.1145/5401.5405) ·
[Hornbæk et al., zooming and overviews, 2002](https://courses.ischool.berkeley.edu/i247/s04/resources/p362-hornbaek.pdf) ·
[Freeman, Lifestreams, 1997](https://web.archive.org/web/20200906151514/http://www.cs.yale.edu/homes/freeman/dissertation/etf.pdf) ·
[Edmundson, Activities in Plasma 6.5](https://planet.kde.org/david-edmundson-2025-09-19-upcoming-changes-to-activities-in-plasma-6-5/) ·
[Nielsen, Windows 8](https://www.nngroup.com/articles/windows-8-disappointing-usability/) ·
[Microsoft, Windows 7 taskbar data, 2008](https://learn.microsoft.com/en-us/archive/blogs/e7/user-interface-starting-launching-and-switching) ·
[niri design principles](https://niri-wm.github.io/niri/Development%3A-Design-Principles.html) ·
[GNOME, rethinking window management](https://blogs.gnome.org/tbernard/2023/07/26/rethinking-window-management/) ·
[Heger, macOS resize corners](https://noheger.at/blog/2026/01/11/the-struggle-of-resizing-windows-on-macos-tahoe/) ·
[BeOS designers interview, 2002](https://www.theregister.com/software/2002/03/29/windows-on-a-database-sliced-and-diced-by-beos-vets/775357)

**Commands** —
[Hendy et al., graphical command line, 2010](https://www.cs.ubc.ca/~joanna/papers/GI2010_Hendy.pdf) ·
[Scarr et al., CommandMaps, 2012](http://hci.cs.umanitoba.ca/assets/publication_files/2012-CHI-CommandMaps.pdf) ·
[Grossman et al., learning hotkeys, 2007](https://www.dgp.toronto.edu/~ravin/papers/chi2007_learninghotkeys.pdf) ·
[Pike, Acme](https://plan9.io/sources/plan9/sys/doc/acme/acme.html) and
[Plumbing](https://www.usenix.org/legacy/event/usenix2000/general/full_papers/pikeplumb/pikeplumb_html/index.html) ·
[Omarchy 4.0 notes](https://github.com/basecamp/omarchy/releases/tag/v4.0.0) ·
[Microsoft, the new Run dialog](https://devblogs.microsoft.com/commandline/the-new-run-dialog-faster-cleaner-and-more-capable)

**Visual language** —
[Piepenbrock et al., polarity and small text, 2014 *(abstract)*](https://pubmed.ncbi.nlm.nih.gov/25141597/) ·
[Buchner et al., luminance, 2009 *(abstract)*](https://pubmed.ncbi.nlm.nih.gov/19562598/) ·
[NN/g, weak signifiers, 2017](https://www.nngroup.com/articles/flat-ui-less-attention-cause-uncertainty/) ·
[Harrison & Vicente, transparent menus, 1996](https://www.chi1996.chistatic.hosting.acm.org/proceedings/papers/Harrison/blh_txt.html) ·
[Mansfield et al., fonts, 1996](https://legge.dl8.umn.edu/sites/legge.psych.umn.edu/files/files/media/mansfield96_psychophysics_of_reading_xv-_font_effects_in_normal_and_low_vision.pdf) ·
[Heer & Robertson, animated transitions, 2007](https://homes.cs.washington.edu/~jheer/files/2007-AnimatedTrans-InfoVis.pdf) ·
[Chang & Ungar, 1993](https://bibliography.selflanguage.org/_static/animation.pdf) ·
[WCAG 3 draft, 2026-09-10](https://www.w3.org/TR/wcag-3.0/) ·
[macOS 27 and Liquid Glass](https://9to5mac.com/2026/09/22/macos-27-gives-you-more-control-over-liquid-glass/)

**Attention, trust, accessibility** —
[Thompson et al., EV certificates, USENIX Security 2019](https://www.usenix.org/system/files/sec19-thompson.pdf) ·
[von Zezschwitz et al., the padlock](https://cs.brown.edu/courses/csci2390/2024/readings/padlock.pdf) ·
[Kim et al., Certified Malware, 2017](http://users.umiacs.umd.edu/~tdumitra/papers/CCS-2017.pdf) ·
[Feng et al., provenance interfaces, 2023](https://ar5iv.labs.arxiv.org/html/2303.12118) ·
[Roesner et al., user-driven access control, 2012](https://homes.cs.washington.edu/~yoshi/papers/udac-oakland2012.pdf) ·
[Dunlap et al., Flatpak and Snap policies, 2022](https://par.nsf.gov/servlets/purl/10356733) ·
[Microsoft, UAC telemetry, 2008](https://learn.microsoft.com/en-us/archive/blogs/e7/user-account-control) ·
[Bravo-Lillo et al., 2013](https://microsoft.com/en-us/research/wp-content/uploads/2016/02/a6_Bravo-Lillo.pdf) ·
[GNOME, focus stealing, 2024](https://blogs.gnome.org/shell-dev/2024/09/20/understanding-gnome-shells-focus-stealing-prevention/) ·
[keylogging through the accessibility bus, 2026](https://linnemanlabs.com/posts/hello-my-name-is-orca/) ·
[Iqbal & Horvitz, 2007](https://www.microsoft.com/en-us/research/wp-content/uploads/2016/11/CHI_2007_Iqbal_Horvitz-1.pdf) ·
[Fitz et al., batching, 2019](https://static1.squarespace.com/static/57a40c19414fb54f51f8095f/t/614a55faa7b89e25f4e48ad1/1632261627146/2019+Fitz+Batching.pdf) ·
[Dekker et al., notifications off, 2025 *(abstract)*](https://pure.uva.nl/ws/files/318963945/Chapter_2.pdf) ·
[Maglio & Campbell, peripheral motion, 2000](https://www.interruptions.net/literature/Maglio-CHI00-p241-maglio.pdf) ·
[Almuhimedi et al., nudges, 2015](https://cs.uwaterloo.ca/~brecht/courses/854-IoT-2016/readings/hci/MobileAppPrivacyNudging_CHI2015.pdf) ·
[GNOME, Newton](https://blogs.gnome.org/a11y/2024/06/18/update-on-newton-the-wayland-native-accessibility-project/) ·
[niri accessibility](https://niri-wm.github.io/niri/Accessibility.html)

**Agents** —
[Microsoft, Ignite 2026](https://blogs.windows.com/windowsexperience/2026/11/17/microsoft-ignite-2026-building-windows-for-the-next-era-of-work/) ·
[Microsoft, Windows quality, March 2026](https://blogs.windows.com/windows-insider/2026/03/20/our-commitment-to-windows-quality/) ·
[Anthropic, approval study](https://claude.com/blog/auto-mode-default-in-claude-code) (vendor-run) ·
[oversight designs compared, CHI 2027](https://arxiv.org/html/2604.04918) ·
[YoloFS, SOSP 2026](https://arxiv.org/html/2604.13536) ·
[ParallelPilot, 2026](https://arxiv.org/html/2609.33113) ·
[RedTeamCUA](https://arxiv.org/html/2505.21936v5) ·
[predictive highlighting and learning, GI 2026](https://cs.uwaterloo.ca/~dvogel/gi2026/papers/1031b.pdf) ·
[Zed parallel agents](https://zed.dev/blog/parallel-agents) ·
[VS Code agents window](https://code.visualstudio.com/docs/agents/run/agents-window) ·
[Firefox AI controls](https://www.firefox.com/en-US/blog/ai-controls/)

**Feel** —
[Schmid et al., latency variation, CHI 2026](https://epub.uni-regensburg.de/78952/1/varying-latency-chi26.pdf) ·
[Schmid et al., typing latency, 2023](https://epub.uni-regensburg.de/55007/1/text-input-latency.pdf) ·
[Deber et al., 2015](https://web.archive.org/web/2020/https://www.tactuallabs.com/papers/howMuchFasterIsFastEnoughCHI15.pdf) ·
[Chen & Thropp, frame rates, 2007 *(abstract)*](https://search.isc.ac/inventory/49/921524.htm) ·
[KWin cursor path](https://zamundaaa.github.io/wayland/2023/08/29/getting-rid-of-cursor-stutter.html) ·
[KWin, making wl_shm fast](https://planet.kde.org/xavers-blog-2026-05-06-making-wl_shm-fast/) ·
[KWin overlays off again](https://invent.kde.org/plasma/kwin/-/merge_requests/10503) ·
[Firefox partial redraw](https://mozillagfx.wordpress.com/2019/10/22/dramatically-reduced-power-usage-in-firefox-70-on-macos-with-core-animation/) ·
[Ser, damage tracking](https://emersion.fr/blog/2019/intro-to-damage-tracking/) ·
[XDG session management](https://wayland.app/protocols/xdg-session-management-v1)

**Where use is heading** —
[IDC AR/VR, Q3 2026](https://www.idc.com/promo/arvr) ·
[Biener et al., a week in VR, 2022](https://ar5iv.labs.arxiv.org/html/2206.03189) ·
[Android connected displays](https://developer.android.com/blog/posts/android-devices-extend-seamlessly-to-connected-displays) ·
[Steam survey](https://store.steampowered.com/hwsurvey/Steam-Hardware-Software-Survey-Welcome-to-Steam) ·
[Riegel et al., voice or text, 2026](https://arxiv.org/pdf/2607.05808) ·
[Arch package statistics](https://pkgstats.archlinux.de/packages/niri) ·
[Haiku, what is stopping you](https://discuss.haiku-os.org/t/whats-stopping-you-from-using-haiku-as-a-primary-system/18300) ·
[SDL and the Wayland default](https://github.com/libsdl-org/SDL/issues/9345) ·
[Wayland input methods, FOSDEM 2026](https://fosdem.org/2026/events/attachments/MVVELP-wayland_input_method_wrap_up/slides/267653/prez_qqcdtrx.pdf) ·
[GNOME clipboard bug, 2015](https://bugzilla.gnome.org/show_bug.cgi?id=759626) ·
[Malleable Software](https://www.inkandswitch.com/essay/malleable-software/)
