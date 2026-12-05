"""An old copy of PR7-U (the release zip unpacked in Downloads, opened from a taskbar pin) while a newer PR7-U is
installed: it says so and offers the installed one, since updates go there and never to the old copy."""
import os

from pr7u import __version__, app


def entry(tmp_path, version, folder="installed"):
    loc = tmp_path / folder
    loc.mkdir(exist_ok=True)
    (loc / "PR7-U.exe").write_bytes(b"")
    return {"DisplayVersion": version, "InstallLocation": str(loc), "UninstallString": ""}


def old_exe(tmp_path):
    d = tmp_path / "Downloads" / "PR7-U-v0.14.0-windows-x64" / "PR7-U"
    d.mkdir(parents=True)
    return str(d / "PR7-U.exe")


def test_an_old_copy_finds_the_newer_installed_one(tmp_path):
    values = entry(tmp_path, "99.0.0")
    found = app.installed_elsewhere(old_exe(tmp_path), reader=lambda appid: values)
    assert found == ("99.0.0", os.path.join(values["InstallLocation"], "PR7-U.exe"))
    started = []
    assert app.offer_installed(found, ask=lambda: True, start=started.append)
    assert started == [[found[1]]]
    assert not app.offer_installed(found, ask=lambda: False, start=started.append)   # No: this copy carries on
    assert len(started) == 1


def test_no_offer_for_the_installed_copy_a_newer_copy_or_none_installed(tmp_path):
    values = entry(tmp_path, "99.0.0")
    here = os.path.join(values["InstallLocation"], "PR7-U.exe")
    assert app.installed_elsewhere(here, reader=lambda appid: values) is None              # the installed one
    older = entry(tmp_path, "0.1.0", "older")
    assert app.installed_elsewhere(old_exe(tmp_path), reader=lambda appid: older) is None  # this copy is newer
    same = entry(tmp_path, __version__, "same")
    assert app.installed_elsewhere(str(tmp_path / "x" / "PR7-U.exe"), reader=lambda appid: same) is None
    assert app.installed_elsewhere(str(tmp_path / "y" / "PR7-U.exe"), reader=lambda appid: None) is None
    gone = dict(values, InstallLocation=str(tmp_path / "removed"))
    assert app.installed_elsewhere(str(tmp_path / "z" / "PR7-U.exe"), reader=lambda appid: gone) is None
    assert app.installed_elsewhere(reader=lambda appid: values) is None                   # from source: never
