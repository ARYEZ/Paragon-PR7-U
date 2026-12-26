# Changelog

## 0.20.0

- **PR7-WP joins the catalog:** the family's word processor for .docx, .odt and .rtf (works like WordPad / LibreOffice
  Writer; for Google Docs downloaded as .docx). Install and update it here like the others.

## 0.19.1

- **The apps are listed in alphabetical order** (PR7-AR, PR7-BK ... PR7-WM, PR7-Z), not the order they joined the
  family; Paragon Photo, not a PR7 app, stays last. Installs and updates run in the same order (updates first, as
  before).

## 0.19.0

- **PR7-FL**, the image flasher (works like balenaEtcher: writes disk images, also packed or from a URL, to
  several USB drives and SD cards at once and verifies them; clones drives), joins the list.

## 0.18.2

- **The header shows the PR7-U mark alone**, at the left where the word PARAGON was: PARAGON is off every family app's header (the owner's choice). The window's title, the installer and the app's name are unchanged.
- **An old copy says so.** Started from somewhere other than where PR7-U is installed (the release zip unpacked in
  Downloads, say, opened from a taskbar pin) while the installed PR7-U is newer, PR7-U says which copy this is and
  offers to open the installed one. Updates always go to the installed PR7-U, so a pin to an old unpacked copy kept
  bringing back its old version after every update.

## 0.18.1

- **The list shows updates when GitHub is asked too often.** GitHub answers its update address only 60 times an hour per internet connection; PR7-U asks once for every app, so a couple of CHECK NOWs (with the apps' own checks) used that up and the list showed "GitHub couldn’t be reached (rate limit exceeded)". Once GitHub says no, each app's newest release is read from GitHub's web pages instead, which that limit doesn't cover, and the API isn't asked again until it resets. PR7-U's own Check for Updates does the same.
- CI's token goes to GitHub's API only, never to the web pages.

## 0.18.0

- **PR7-VE**, the video editor (works like DaVinci Resolve: an EDIT page with media pool, timeline, cuts and
  dissolves, and a DELIVER page with presets and a render queue), joins the list.

## 0.17.0

- **PR7-L is retired**: PR7-H (0.8.0 and later) took in all of PR7-L as its TAGS section. PR7-U no longer offers
  PR7-L for new installs, and INSTALL ALL / `--install all` leave it out.
- Where PR7-L is installed, it is still listed (marked RETIRED) so it can be updated to its last release, which offers
  to open PR7-H and uninstall PR7-L, or be removed from here.

## 0.16.0

- **PR7-H**, the batch renamer and media manager (renames like Advanced Renamer; movie, TV and music libraries,
  TMDB scraping and Kodi NFOs like tinyMediaManager; the Harvester for yt-dlp downloads), joins the list.

## 0.15.0

- **Paragon Photo** (image editor, works like Photoshop) joins the list. It installs with its own Windows Installer
  package (the `.msi` from its latest release, per user, silently with msiexec) and is found by its permanent
  UpgradeCode, so updates and Uninstall work as they do for the PR7 apps.

## 0.14.0

- Three more apps join the list: **PR7-HW** hardware information (works like HWiNFO / CPU-Z), **PR7-BK** backups
  (Duplicati) and **PR7-TM** terminal (Windows Terminal / PuTTY).

## 0.13.0

- Four more apps join the list: **PR7-HX** hex editor (works like HxD), **PR7-DB** SQLite browser (DB Browser for
  SQLite), **PR7-UN** uninstaller (Revo Uninstaller) and **PR7-LN** launcher (Flow Launcher).

## 0.12.0

- **PR7-WM**, file and folder compare (works like WinMerge), joins the list.

## 0.11.0

- **PR7-AR**, the startup manager (works like Autoruns), joins the list.

## 0.10.0

- **PR7-FS**, folder comparison and sync (works like FreeFileSync), joins the list.

## 0.9.0

- **PR7-HB**, the video converter (works like HandBrake), joins the list: install, update and remove it with the rest of the family.

## 0.8.0

- **One finish for the whole family.** Choosing OBSIDIAN or AURORA here switches every Paragon app, open ones included (within a couple of seconds), and every app starts in the family's choice.
- In AURORA, group titles and selected rows are dark and readable (they were white on the light finish).

## 0.7.0

- **Install and update everything in one go.** Your Paragon apps has one button for whatever is waiting: UPDATE ALL
  (updates only), INSTALL ALL (the apps you don't have yet) or UPDATE AND INSTALL ALL (both, updates first). When both
  are waiting, UPDATE ONLY brings your apps up to date without adding the rest of the family. New apps install with
  the same quiet first-install choices as on first start, so a batch never stops at a Windows permission prompt.

## 0.6.0

- **PR7-SM** (system monitor, works like Process Explorer) joins the family.

## 0.5.0

- **PR7-PM** (password manager, works like KeePassXC) joins the family.

## 0.4.0

- **PR7-IS** (instant file search, works like Everything) joins the family. A first install from PR7-U leaves out
  its index service, so installing the family never stops for a Windows permission prompt; PR7-IS offers to
  install the service itself.

## 0.3.0

- **PR7-CB** (clipboard history, works like Ditto) joins the family.
- **PR7-DU** (disk usage, works like WizTree) joins the family: Install the family offers it, and Your Paragon
  apps opens, updates and removes it like the others.
- Check for Updates in the other family apps now offers PR7-U.

## 0.1.0

- First release: the one download for the Paragon PR7 family. **Install the family** ticks every app that's missing
  or behind and installs them one after another, each with its own installer from its latest GitHub release (silent,
  per user). It shows each app's download and install progress and a total, and you can cancel. If one app fails,
  the others still install. **Your Paragon apps** shows OPEN, UPDATE or INSTALL for each app, its release notes,
  uninstall, and UPDATE ALL. The command line has `--install`, `--uninstall` and `--list`. The OBSIDIAN and AURORA
  finishes are both here, and PR7-U updates itself like the other apps.
