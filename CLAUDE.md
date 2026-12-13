# Paragon PR7-U: notes for Claude

**Paragon PR7-U** is the owner's family installer: Python (**PySide6**) that installs, updates and removes the Paragon
PR7 family (PR7-Z, W, L, F, E, R, P, M, Q, DU, CB, IS, PM, SM, HB, FS, AR, WM, HX, DB, UN, LN, HW, BK, TM, H, VE, FL `ARYEZ/Paragon-PR7-*`; the newer ones have two letters: `App.letter` is
  whatever follows "PR7-"), each from its own latest GitHub release, in the
family look. Windows 10/11 x64 is the target; it runs on Linux for tests. The owner writes Python; explain the why.

## How it's built

- `pr7u/catalog.py` (no Qt): `APPS` (letter, what it is, works like; repo and AppId derived, AppIds from `family.py`),
  `pick("all"|"Z,W")`, `installed(app, reader)` from HKCU `Uninstall\{AppId}_is1` (DisplayVersion, InstallLocation,
  UninstallString), `uninstall_command` (unins000.exe /VERYSILENT ...). `App.retired` (PR7-L: now PR7-H's TAGS):
  `Row.state` "retired" while it isn't installed, so it's never offered (choose list, INSTALL ALL, `--install all`);
  installed, it updates and uninstalls as usual and its row says RETIRED. A new family app: add it to `family.APPS`, to
  `catalog.APPS`, copy its `icons/app.png` to `pr7u/icons/apps/<letter>.png`, and add its AppId to every app's family.py.
- `pr7u/releases.py` (no Qt): `latest(app, fetch)` (GitHub's releases/latest of the app's repo; 404 = no release; the
  asset `PR7-X-Setup-*.exe`), `Row.state` new / update / current / unreleased / error, `survey` (all apps at once),
  `install` (updates.download to a temp folder, then the setup with /VERYSILENT /SUPPRESSMSGBOXES /NORESTART
  /CLOSEAPPLICATIONS plus the app's `first_args` on a first install, then the version re-read), `uninstall` (waits for
  the entry to go: Inno's uninstaller returns before it's done). `PR7U_GITHUB_TOKEN` is for CI only (rate limit).
- **MSI apps** (Paragon Photo, `ARYEZ/Paragon-Photo`, Rust): `App(kind="msi", title=, repo_name=)`; its AppId is its
  UpgradeCode in `family.MSI_APPS`; `family.msi_entry` finds the product by the packed UpgradeCode (HKCU / HKLM
  Installer\UpgradeCodes) -> Uninstall\{ProductCode}; install = `msiexec /i ... /qn MSIINSTALLPERUSER=1` (3010 = done),
  uninstall = `msiexec /x {ProductCode} /qn`; asset `paragon-photo-*-windows-x64.msi`; icon `icons/apps/photo.png`.
- PR7-W's "Replace Windows Notepad" task is ticked by default and needs UAC: a first install passes
  `/MERGETASKS=!replacenotepad` (catalog `first_args`), so a batch never stops at a UAC prompt.
- `pr7u/main_window.py`: one list of `RowWidget`s rebuilt per mode (choose / progress / manage); survey and jobs on
  worker threads, news through `_Bridge` queued signals; `sync = True` runs them inline (tests); `answers` for every
  question (`_ask`, `_say`, launch, url, menu). `app.py`: one window per user (QLocalSocket hand-off, PR7-R's Windows
  fix), `--choose`, `--install/--uninstall SPEC`, `--list OUT.json`; `_stdout` gives the windowed exe a stdout;
  `installed_elsewhere` / `offer_installed`: a frozen copy that isn't the installed one, with a newer one installed,
  offers to open that (a pin to the release zip's old copy).
- Installer `installer/pr7u.iss` (per user, AppId {12226380-56E6-4D77-8F5C-8052A0AE4183} permanent); the finish page runs
  `--choose`. CI installs it, `tools/verify_install.py installed` uses the installed PR7-U for real: --list, --install
  all (each app at its latest release), --uninstall all; then uninstalls PR7-U, `... uninstalled`.
- Updates (PR7-U itself): `pr7u/updates.py` / `update_ui.py`, the family's files (keep them in step); PR7-U's own update_ui never offers itself; `family.py`.

- `pr7u/finish.py` (no Qt): the family's finish (OBSIDIAN / AURORA), one choice for every app: HKCU\Software\Paragon\Family "Finish" (a file elsewhere; PARAGON_FAMILY_FILE in tests, conftest). `finish.start` at start-up, `set_finish` saves it, app.py's 2 s timer `finish.follow`s another app's switch. The same file in every family app: keep them in step.

## The look (family rules)

- Theme is PR7-Q's (OBSIDIAN + AURORA via `theme.set_finish`; the window's `stylesheet()` adds the gradient button
  `kind="primary"` and rows). Colours: the family's only; Inter; labels UPPER CASE.
- The PR7-U mark: PR7 `Logo.cpp` geometry plus a U (`widgets.U_SHAPE`); icon by `tools/make_icon.py`, wizard art by
  `tools/make_installer_art.py`. Check visuals with `QT_SCALE_FACTOR=2 python tools/screenshots.py OUT`.

## Rules

- Tests: `python -m pytest` (offscreen) against a stand-in family (`conftest.Family`: GitHub's JSON, setups on a local
  web server, uninstall entries, installers that write them). Never the real settings, registry or network.
- Releases: bump `__version__` in `pr7u/__init__.py` and add a `## x.y.z` section to CHANGELOG.md, then push:
  CI publishes that version by itself once every check has passed (the "Is this version released yet?"
  step; this session can't start workflows or push tags). Run workflow / `v*` tags still work.
