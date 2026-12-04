"""Screenshots of the real PR7-U window on a stand-in family (no network, nothing installed):
QT_SCALE_FACTOR=2 python tools/screenshots.py OUT_DIR"""
import json
import os
import sys
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import tempfile  # noqa: E402

from PySide6.QtCore import QSettings  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

QSettings.setDefaultFormat(QSettings.Format.IniFormat)
QSettings.setPath(QSettings.Format.IniFormat, QSettings.Scope.UserScope, tempfile.mkdtemp())   # not the real ones

from pr7u import catalog, family, theme  # noqa: E402
from pr7u.main_window import MainWindow  # noqa: E402

out = Path(sys.argv[1] if len(sys.argv) > 1 else "docs/screenshots")
out.mkdir(parents=True, exist_ok=True)
app = QApplication([])
theme.load_fonts()

# A stand-in release for every app in the catalogue, so a new family app never breaks this script. The first ones
# keep the versions and sizes the screenshots have always shown; the rest get a first release of a usual size.
SHOWN = {"Z": ("0.4.0", 36.4), "W": ("0.3.0", 27.4), "L": ("0.10.0", 36.9), "F": ("0.5.0", 42.1),
         "E": ("1.1.0", 42.4), "R": ("0.1.0", 38.0), "P": ("0.1.0", 37.2), "M": ("0.1.0", 61.5),
         "Q": ("0.1.0", 35.4), "H": ("0.8.0", 64.8), "PHOTO": ("0.23.1", 18.6)}
LATEST = {a.letter: SHOWN.get(a.letter, ("0.1.0", 36.0))[0] for a in catalog.APPS}
SIZES = {a.letter: SHOWN.get(a.letter, ("0.1.0", 36.0))[1] for a in catalog.APPS}
BY_REPO = {a.repo.lower(): a for a in catalog.APPS}
registry = {}


def fetch(url):
    """GitHub's releases/latest answer for the app whose repository the address names."""
    a = BY_REPO[url.split("/repos/")[1].rsplit("/releases", 1)[0].lower()]
    v = LATEST[a.letter]
    asset = f"paragon-photo-{v}-windows-x64.msi" if a.kind == "msi" else f"{a.name}-Setup-{v}.exe"
    return json.dumps({"tag_name": f"v{v}", "html_url": "", "body": "",
                       "assets": [{"name": asset, "size": int(SIZES[a.letter] * 1e6),
                                   "browser_download_url": "http://localhost/x"}]}).encode()


def have(k, v):
    registry[family.APPS[f"PR7-{k}"]] = {"DisplayVersion": v, "InstallLocation": "", "UninstallString": ""}


def window():
    w = MainWindow(fetch=fetch, reader=registry.get)
    w.sync = True
    w.resize(980, 860)
    w.show()
    return w


def shoot(w, name):
    app.processEvents()
    w.grab().save(str(out / name))
    print(out / name)


have("Z", "0.3.0"); have("W", "0.2.0"); have("E", "1.1.0")
w = window(); w.start = "choose"; w.refresh()
shoot(w, "choose.png")

w.running = True
JOB = ["Z", "W", "F", "R", "P", "M", "Q", "DU", "CB", "H"]   # the rows on screen, in family order
w.job = [(k, "install") for k in JOB]
w.results = {}
w.job_bytes = (0, int(sum(SIZES[k] for k, _ in w.job) * 1e6))
w._show("progress")
states = {"Z": ("done", "UPDATED TO 0.4.0"), "W": ("done", "UPDATED TO 0.3.0"),
          "F": ("install", "INSTALLING..."), "E": ("skip", "UP TO DATE"), "R": ("download", "17.5 MB OF 38.0 MB"),
          "P": ("wait", "WAITING"), "M": ("wait", "WAITING"), "Q": ("wait", "WAITING"),
          "DU": ("wait", "WAITING"), "CB": ("wait", "WAITING"), "H": ("wait", "WAITING")}
for k, (kind, text) in states.items():
    w.widgets[k].show_progress(kind, text, 0.46 if kind == "download" else None)
    if kind == "done":
        w.results[k] = "done"
w._current = ("R", int(17.5e6))
w._progress_summary()
shoot(w, "installing.png")
w.running = False
w.close()

for k in ["H", "R", "P", "M", "Q"]:              # a few apps installed and up to date; PR7-L (retired) isn't
    have(k, LATEST[k])
have("Z", "0.4.0")
w = window()
w.set_finish("aurora")
w.refresh()
shoot(w, "manage_aurora.png")
w.set_finish("obsidian")
w.close()
