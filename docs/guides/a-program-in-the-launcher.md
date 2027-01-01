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
Icon=jalwa
```

The launcher reads these files each time it opens, so nothing has to be started again after an install. A tap of the Super key
opens it, and so do Ctrl+F2 and a click on the mark in the corner.

| Line | What the launcher does with it |
|---|---|
| `Name` | the row, and the name of its window; needed, at most 63 bytes. A title that the program sets stands behind it: "Jalwa: a song" |
| `Exec` | what is started; needed. A name without a `/` is looked for in `/bin`, `/usr/bin` and `/usr/local/bin`. `%F` and the like are left out |
| `GenericName` | what it is, in the second column. It finds the row as well: "media"; at most 47 bytes |
| `Keywords` | more words that find it, with `;` between them; at most 79 bytes |
| `Icon` | the picture beside its name, in the launcher and on its window's entry on the panel; [below](#its-icon) |
| `Type` | anything but `Application` leaves the file out |
| `Terminal`, `NoDisplay`, `Hidden` | `true` leaves it out |

Everything else is passed over, translations too. A value that is longer than it may be counts as missing.

## Its icon

The desktop looks in this order, and the first one that is there counts:

1. **The package's own.** `Icon=jalwa` is the file `/usr/share/icons/hicolor/scalable/apps/jalwa.svg`, where freedesktop.org has a package
   put it. A whole path that ends in `.svg` is taken as it is. A name with a `/` or `..` in it is none, and so is a path to anything but an
   SVG.
2. **The set that the desktop has with it**, by that name: abacus, aequi, agnostic, crab, cyrius-doom (as `doom` too), demiurge, jalwa, mneme,
   photisnadi, puka, pygmalion, secureyeoman, settle, shruti, tanur, tarang, tazama, thoth, vidhana and voyager.
3. **The same set by the name of the program's file.** A file with `Exec=puka` and `Icon=utilities-terminal` has puka's, and so has one
   without an `Icon`.
4. None. The name stands alone, in the same place as the others.

Several files that start the same program are one row. Its icon is the one that the last of them names, in the order of the files' names.

An icon is drawn 16 pixels wide and high, so give it a square `viewBox` and edges that fall on whole pixels at that size.
**`currentColor` is the colour of the name beside it**, in every theme and on the row that is marked. Any other colour is drawn as it is. ⚠ A shape
that says nothing about its `fill` is black, by SVG, and nobody sees it on a dark theme.

What is read is paths, circles, rectangles, groups and transforms, and no gradient, no text and no picture within
([rekhachitra](https://github.com/MacCracken/rekhachitra) has the whole list). A file of more than 64 KB, one that is no SVG, one in which
nothing can be drawn and one that takes much longer than an icon does are not used. The log says so once, with the file's name, and the next of
the four stands in.

The launcher looks each time it opens whether the file is another one. An open window gets the new icon at the same time. Where so many
windows are open that the panel has no room for a name and its icon, the name stays.

## What the program has to do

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

On Linux these files are not read: the programs they belong to speak Wayland or X11. There the launcher has the ones that `--client` starts,
with an icon of the set where it has one for the program's file. Their windows have none on the panel: a program connects by itself there,
and the desktop does not know which one it is.
