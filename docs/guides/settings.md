# Settings that last

The desktop keeps two small text files in `~/.aethersafha/`. On agnos `HOME` is `/`, so they are in `/.aethersafha/`.

## `config.cyml` — yours to edit

Or change it in a window: [settle](https://github.com/MacCracken/settle), "settings" in the launcher. It writes the same file.

```toml
theme = "mudra-dark"            # mudra-dark, mudra-light, shanta-dark, shanta-light
wallpaper = "~/picture.png"     # a PNG or a JPEG, up to 16 MB
utc-offset = "-08:00"           # how far the clock here is from UTC: -08:00, +5:30, 2
pointer = "arrow"               # arrow, or mark: an arrow that is drawn after the mark of AGNOS
```

- **There is no file until it is needed.** Make it yourself, or press Ctrl+F3 to choose a theme, which writes it.
- **A change shows within a second or two,** while the desktop runs. There is nothing to restart.
- **A line you leave out, or one with nothing in its quotes, is as if it had never been:** the first theme, no wallpaper, a clock that says UTC,
  the plain arrow.
- **A line that is wrong changes nothing.** A notice says which one it is and why, until you put it right. The other lines count.
- **Ctrl+F3 changes the `theme` line and nothing else.** Your comments and the order stay. If the file is a link into a folder of
  dotfiles, the file there is written.
- **The pointer has the theme's colours,** and another theme changes them with everything else. `pointer` is about the arrow alone: the
  hand, the text cursor and the shapes over a window's edges are the same with both.
- `--wallpaper` and `--utc-offset` on the command line stand over the file for that run.
- ⚠ The offset is a number and no time zone. Where the clocks change in spring and autumn, change it here.

## `places.cyml` — the desktop's own

```toml
"crab" = [190, 210]
"puka" = [30, 50]
"puka 2" = [600, 300]
```

Where each program's window was, across and down in pixels. A window opens there the next time. The desktop writes the whole file, so
edit it only while the desktop is not running, for instance to take a line out. It keeps the 64 that were used last.
