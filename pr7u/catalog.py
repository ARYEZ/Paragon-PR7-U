"""The Paragon PR7 family as PR7-U knows it (no Qt): each app's letter, what it is, the program it works like, its
GitHub repository and its permanent AppId (from family.py), and what is installed on this computer.

Installed apps are read from their installers' uninstall entries (HKCU\\...\\Uninstall\\{AppId}_is1, written by
Inno Setup): DisplayVersion, InstallLocation and UninstallString. `reader` replaces the registry in tests."""

from __future__ import annotations

import os
import shlex
import sys
from dataclasses import dataclass, field
from pathlib import Path

from . import family

ICONS = Path(__file__).parent / "icons" / "apps"
UNINSTALL = r"Software\Microsoft\Windows\CurrentVersion\Uninstall\{}_is1"


@dataclass(frozen=True)
class App:
    letter: str                   # the short name PR7-U knows it by (PR7-<letter>; PHOTO for Paragon Photo)
    what: str
    like: str
    first_args: tuple = ()        # extra installer switches for a first install only (see PR7-W)
    title: str = ""               # a family app not named PR7-<letter> (Paragon Photo)
    kind: str = "inno"            # its installer: Inno Setup's setup .exe, or "msi"
    repo_name: str = ""           # its GitHub repository, when not Paragon-PR7-<letter>
    # A retired app (its work moved to another family app): not offered for new installs, but where it's installed
    # PR7-U still updates it (its last release says where to go) and removes it. The text says where it went.
    retired: str = ""

    @property
    def name(self) -> str:
        return self.title or f"PR7-{self.letter}"

    @property
    def repo(self) -> str:
        return f"ARYEZ/{self.repo_name or 'Paragon-PR7-' + self.letter}"

    @property
    def appid(self) -> str:
        """Its permanent id: Inno Setup's AppId, or an MSI's UpgradeCode."""
        return family.MSI_APPS[self.name][0] if self.kind == "msi" else family.APPS[self.name]

    @property
    def icon(self) -> str:
        return str(ICONS / f"{self.letter.lower()}.png")


APPS = [
    App("Z", "Archive manager", "7-Zip"),
    # Its "Replace Windows Notepad" task is ticked by default and asks for administrator permission: a first install
    # from PR7-U leaves it out, so a batch of installs never stops at a UAC prompt (PR7-W's Settings turn it on).
    App("W", "Text editor", "Notepad2", ("/MERGETASKS=!replacenotepad",)),
    # Retired: PR7-H 0.8 took in all of PR7-L as its TAGS section. PR7-L 0.10.0 says so and offers to uninstall.
    App("L", "Tag editor", "Mp3tag", retired="Now PR7-H's TAGS section"),
    App("F", "File transfer", "FileZilla"),
    App("E", "File manager", "GNOME Files"),
    App("R", "PDF reader", "SumatraPDF"),
    App("P", "Image viewer", "IrfanView"),
    App("M", "Media player", "MPC-HC"),
    App("Q", "Screenshots", "Greenshot"),
    App("DU", "Disk usage", "WizTree"),          # Paragon-PR7-D was already taken: two letters
    App("CB", "Clipboard history", "Ditto"),     # Paragon-PR7-C was too
    # Its index service task needs administrator permission once: a first install from PR7-U leaves it out (no UAC
    # prompt mid-batch); PR7-IS's window then offers INSTALL THE INDEX SERVICE.
    App("IS", "File search", "Everything", ("/MERGETASKS=!service",)),
    App("PM", "Password manager", "KeePassXC"),
    App("SM", "System monitor", "Process Explorer"),   # Replace Task Manager (admin) is unticked: no switch needed
    App("HB", "Video converter", "HandBrake"),
    App("FS", "Folder sync", "FreeFileSync"),
    App("AR", "Startup manager", "Autoruns"),
    App("WM", "File compare", "WinMerge"),
    App("HX", "Hex editor", "HxD"),
    App("DB", "SQLite browser", "DB Browser for SQLite"),
    App("UN", "Uninstaller", "Revo Uninstaller"),
    App("LN", "Launcher", "Flow Launcher"),
    App("HW", "Hardware information", "HWiNFO / CPU-Z"),
    App("BK", "Backups", "Duplicati"),
    App("TM", "Terminal", "Windows Terminal / PuTTY"),
    App("H", "Batch renamer and media manager", "Advanced Renamer / tinyMediaManager"),
    App("VE", "Video editor", "DaVinci Resolve"),
    App("FL", "Image flasher", "balenaEtcher"),
    App("WP", "Word processor", "WordPad / LibreOffice Writer"),
    # Rust, a fork of PhotoCraft, with an MSI installer (per-user; a newer one replaces the older by its UpgradeCode)
    App("PHOTO", "Image editor", "Photoshop", title="Paragon Photo", kind="msi", repo_name="Paragon-Photo"),
]
# Shown, installed and listed in alphabetical order (PR7-AR ... PR7-Z), whatever order they joined in above; Paragon
# Photo, not a PR7 app, last.
APPS = sorted(APPS, key=lambda a: (a.letter == "PHOTO", a.letter))
BY_LETTER = {a.letter: a for a in APPS}


def pick(spec: str) -> list[App]:
    """ "all" or letters / names ("Z,W", "pr7-q") -> apps in catalogue order; unknown ones raise ValueError. "all"
    includes retired apps: what's done with them depends on whether they're installed (`releases.Row.state`)."""
    if spec.strip().lower() == "all":
        return list(APPS)
    want = set()
    spec = spec.upper().replace("PARAGON PHOTO", "PHOTO").replace("PARAGON-PHOTO", "PHOTO")
    for part in spec.replace(" ", ",").split(","):
        part = part.strip().removeprefix("PR7-")
        if not part:
            continue
        if part not in BY_LETTER:
            raise ValueError(f"No family app called {part!r}.")
        want.add(part)
    return [a for a in APPS if a.letter in want]


@dataclass
class Installed:
    version: str
    location: str = ""
    uninstall: str = ""           # the uninstaller's command line as Windows keeps it
    extra: dict = field(default_factory=dict)

    @property
    def exe(self) -> str:
        if self.extra.get("exe"):
            return self.extra["exe"]
        return os.path.join(self.location, f"{self.extra.get('name', '')}.exe") if self.location else ""


def _registry(appid: str) -> dict | None:
    if sys.platform != "win32":
        return None
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, UNINSTALL.format(appid)) as k:
            out = {}
            for name in ("DisplayVersion", "InstallLocation", "UninstallString"):
                try:
                    out[name] = str(winreg.QueryValueEx(k, name)[0])
                except OSError:
                    out[name] = ""
            return out
    except OSError:
        return None


def installed(app: App, reader=None) -> Installed | None:
    """What's installed of `app`, or None. `reader(appid)` -> the uninstall entry's values or None (tests); for an
    MSI app the AppId is its UpgradeCode and the values carry its ProductCode."""
    if app.kind == "msi":
        values = reader(app.appid) if reader else family.msi_entry(app.name)
        if not values:
            return None
        exe = family.find(app.name) if reader is None else ""
        return Installed(values.get("DisplayVersion", "") or "?", values.get("InstallLocation", ""),
                         values.get("UninstallString", ""),
                         {"name": app.name, "kind": "msi", "product": values.get("ProductCode", ""), "exe": exe or ""})
    values = (reader or _registry)(app.appid)
    if not values:
        return None
    return Installed(values.get("DisplayVersion", "") or "?", values.get("InstallLocation", ""),
                     values.get("UninstallString", ""), {"name": app.name})


def uninstall_command(inst: Installed) -> list[str]:
    """The uninstaller, quiet: Inno Setup's unins000.exe with /VERYSILENT (no questions, no windows); an MSI app:
    msiexec /x with its product code, /qn."""
    if inst.extra.get("kind") == "msi":
        if not inst.extra.get("product"):
            raise ValueError("Windows has no uninstaller for it.")
        return ["msiexec", "/x", inst.extra["product"], "/qn", "/norestart"]
    cmd = inst.uninstall.strip()
    if not cmd:
        if not inst.location:
            raise ValueError("Windows has no uninstaller for it.")
        cmd = f'"{os.path.join(inst.location, "unins000.exe")}"'
    parts = shlex.split(cmd, posix=False)
    exe = parts[0].strip('"')
    return [exe, *[p for p in parts[1:] if p.upper() not in ("/SILENT", "/VERYSILENT")],
            "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART"]
