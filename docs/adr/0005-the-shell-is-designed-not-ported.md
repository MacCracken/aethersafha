# 0005 — The shell is designed, not ported

**Status**: Accepted
**Date**: 2026-12-29

## Context

`CLAUDE.md` holds this repo to what the Rust original did, and a divergence needs an ADR. That fitted the 0.17.x arc, which
closed the parity and deleted `rust-old/`. It does not fit the shell. **The Rust binary never created a window or drew a frame**
(ADR 0004), so its panel, its welcome card and its window decorations are library code that no person ever used, and there is
nothing in it to match for a window list, a searchable launcher or a settings file.

On 2026-12-26 the operator gave the visible shell a line of its own, 0.19.x, and decided what the accent colour means. The roadmap
asks for one ADR to open it. The case for each part, with its evidence, is in
[`../development/planning/desktop-design-ideas.md`](../development/planning/desktop-design-ideas.md).

## Decision

**What a person sees and does in the desktop's own surfaces follows the design document and the roadmap, and no longer Rust.** Those
surfaces are the panel, the launcher, notices, title bars, the empty desktop, the order in which keys go through the windows, and
where a new window opens. Everything under them stays as it is: ADR 0003 keeps its record of the window, damage, input and
security code, and a divergence there still needs an ADR of its own.

What that supersedes, as each part ships:

| Part | Was | Is | Roadmap |
|---|---|---|---|
| **The accent** | Rust: any highlight | Where the keys go, and nothing else (operator, 2026-12-26). While the launcher is open it is the launcher's, and the window under it has none | SH4 |
| **Title-bar buttons** | Rust: three filled squares in red, amber and grey | A line, a box and a cross in the title's ink | SH4 |
| **A title too long for a very narrow window** | Rust: drawn whole when its box has two cells or fewer, so under the buttons and past the window's edge | Ends where the buttons begin (ADR 0003, *Window captions*, no longer holds there) | SH4 |
| **The launcher's selected row** | a slightly lighter fill | A bar of ink with the text in the panel's colour | SH4 |
| **The launcher** | Rust: a registry that nothing drew; here a list of programs, by the arrow keys | One list of programs, open windows and what the desktop does, narrowed by typing, and by the mouse as well. Every key is its own while it is up | SH3 |
| **What can be started** | Rust: 14 fixed entries | The desktop's own rows, and a `.desktop` file for each installed program | SH3 |
| **The panel's corner** | Rust: nothing | The mark of AGNOS (operator, 2026-12-29), in the text's colour alone: its amber disk would be a spot of colour that is always there, and each colour on the panel says one thing. It opens the launcher | SH3 |
| **Notice stripes** | critical, high, normal, low in alert, accent, hairline, mute | in alert, ink, mute, hairline: each quieter than the one before | SH4 |
| **The panel** | Rust: gauges without a name | A window list, a clock, named status, a way to leave | SH1, SH2 |
| **Ctrl+Tab** | Rust: the window raised longest ago | The window you were in before; again with Ctrl held, the one before that | SH1 |
| **Super** | Rust: no key of its own; here Ctrl alone was the desktop's | It does what Ctrl does. With Super alone Up maximizes (as on GNOME and Windows) and H puts a window away (as on GNOME and macOS); Left, Right and Down stay unbound, because elsewhere they tile. No key pressed with it is a program's | SK1 |
| **A tap of Super** | nothing | It opens the launcher, and another one shuts it. A key, a click or the wheel between press and release makes it none; moving the mouse does not, and there is no time limit | SK1 |
| **What a program says of its window** | Rust: the caption is the client's title, whatever it says | The desktop's own name for the program, and the title behind a colon: "voyager: Example Domain". The name comes first and is never cut for the title, so no program can look like another one or like the desktop. What stands behind the colon is the program's, in any wording, and a window whose client has gone shows no colon: "voyager (gone)". On the panel such an entry has one width, so that no title moves another entry | D9 |
| **Another pointer** | Rust drew none; here it was the arrow | A program can have the text cursor, the hand or none over its own content, and nowhere else. New scope: neither ADR 0002's list nor a roadmap row asked for it, voyager and cylander did | none |
| **How the pointer looks** | Rust drew none; here it was white with a black outline and hard edges, whatever the theme | Drawn with smooth edges in the theme's own colours (operator, 2026-12-31): the body is the ink, and the rim around it the background, or on a light theme the lighter colour of a window. Never the accent, because the pointer is not where the keys go. The arrow is a choice in the settings, a plain one or one that is drawn after the A of the mark; every other shape is the same in both | none |
| **An edge that can be dragged** | Rust: nothing shows it; here the arrow | The pointer says which way the edge goes, exactly where a press takes hold of it, and for as long as it is held. Moving a window keeps the arrow. No program can ask for these shapes, because they say something about the desktop | none |
| **Two windows of one title** | Rust: the same caption | The second one is "puka 2", on its title bar and in the list | SH1 |
| **Leaving** | Rust: no key of its own; here Ctrl+Q ended the desktop at once | Ctrl+Q and "Leave" ask, name what closes, and on agnos restart the machine or turn it off | SH2 |
| **The mark for notices** | Rust: a red badge whatever they say | Their number in words, in the colour of what they are: to read, waiting for an answer, or something broke | SH2 |
| **What lasts** | Rust: nothing; every start is the first | The theme, the wallpaper, the clock's offset and where each program's window was, in two text files | SH5 |
| **Changing a setting** | Rust: quick settings that only logged (retired, ADR 0004) | settle, a program of its own that writes the settings file; the desktop follows the file and knows nothing of the program | SH7 |
| **Where a new window opens** | the next of three steps, whatever stands there | Where the last one of its name was, else the next step that is free | SH5 |
| **An empty desktop** | the background and the panel | The same: nothing is written on it (operator, 2026-12-29). The welcome card stays, and says "A General Networked Operating System" | none |

A row counts from the release that ships it. Until then the old behaviour stands and its tests hold it.

## Consequences

- **Positive** — the shell can be judged by whether it is good, and not by whether Rust had it. One ADR covers the line, so its items
  need none each.
- **Positive** — "the accent is on what has the keys" is a rule a test can hold (`tests/desktop.tcyr`), in all four themes.
- **Negative** — for these surfaces the correctness bar is no longer a source to compare with. What replaces it is the roadmap's *done
  when* lines and tests over composited pixels, and those have to be written.
- **Negative** — a close button without red is one habit less for whoever comes from another desktop. `alert` keeps its single job:
  something broke.
- **Neutral** — clients draw their own accents. dhancha's and crab's come into line in their own releases.

## Alternatives considered

- **One ADR for each item.** Six records that all say "Rust had nothing here".
- **Keep the parity bar and record divergences in ADR 0003.** That one is the record of a finished port. A list of new features in it
  would hide what the port decided.
- **Colour on the buttons beside the shapes.** It would keep the habit, and give `alert` and `held` a second meaning on every window
  at all times.
