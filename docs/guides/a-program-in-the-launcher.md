# A program in the launcher

On agnos a program is in the desktop's launcher when its package puts one small file into `/usr/share/applications`. It is a
[freedesktop.org desktop entry](https://specifications.freedesktop.org/desktop-entry-spec/latest/), and its name ends in `.desktop`:

```ini
[Desktop Entry]
Type=Application
Name=Jalwa
GenericName=Media Player
Keywords=music;video;
Exec=jalwa gui
```

The launcher reads these files each time it opens, so nothing has to be started again after an install. A tap of the Super key
opens it, and so do Ctrl+F2 and a click on the mark in the corner.

| Line | What the launcher does with it |
|---|---|
| `Name` | the row, and the name of its window; needed, at most 63 bytes. A title that the program sets stands behind it: "Jalwa: a song" |
| `Exec` | what is started; needed. A name without a `/` is looked for in `/bin`, `/usr/bin` and `/usr/local/bin`. `%F` and the like are left out |
| `GenericName` | what it is, in the second column. It finds the row as well: "media"; at most 47 bytes |
| `Keywords` | more words that find it, with `;` between them; at most 79 bytes |
| `Type` | anything but `Application` leaves the file out |
| `Terminal`, `NoDisplay`, `Hidden` | `true` leaves it out |

Everything else is passed over, translations too. A value that is longer than it may be counts as missing.

**The program has to speak setu.** It is started as any other
([`../architecture/001-setu-client-contract.md`](../architecture/001-setu-client-contract.md)), and one that ends before it has opened a window gets a notice that says so.

**End with 0 when you mean to end.** The window then goes with the program. With any other exit code it stays, marked `(gone)`, and a
notice says how the program ended, for the desktop takes it that something broke.

Eight programs run at once. The ninth is not started, and a notice says so.

## When it is not in the list

- The program itself is not there. A row for it would do nothing, so it has none.
- `Exec` has quotes or a backslash in it, or the whole line with the program's path is longer than 127 bytes. The kernel's spawn call takes no more, and
  knows no quotes.
- The list is full: 64 programs. The first one that is left out is named in the log.
- There are more than 256 files in the directory. Then none is read, and the log says so.

A program the desktop knows by itself (puka, crab, thoth, abacus, jalwa, DOOM) keeps its row and its name. Its file says what it is.

On Linux these files are not read: the programs they belong to speak Wayland or X11. There the launcher has the ones that `--client` starts.
