from pathlib import Path

import pytest

from pr7u import catalog, family, releases
from pr7u.updates import UpdateError


def test_the_catalog_is_the_whole_family():
    from conftest import LETTERS
    assert [a.name for a in catalog.APPS] == [f"PR7-{x}" for x in sorted(LETTERS)] + ["Paragon Photo"]   # A to Z
    assert len({a.appid for a in catalog.APPS}) == 30 and family.APPS["PR7-U"] not in {a.appid for a in catalog.APPS}
    for a in catalog.APPS:
        assert Path(a.icon).is_file()
        assert a.repo == ("ARYEZ/Paragon-Photo" if a.kind == "msi" else f"ARYEZ/Paragon-{a.name}")
    assert catalog.BY_LETTER["PHOTO"].appid == "{39556261-EBF9-45B1-A598-0799CD533032}"   # its MSI UpgradeCode
    assert [a.letter for a in catalog.pick("q, PR7-z")] == ["Q", "Z"]       # catalogue (alphabetical) order
    assert len(catalog.pick("all")) == 30 and [a.name for a in catalog.pick("du")] == ["PR7-DU"]
    assert [a.name for a in catalog.pick("photo")] == [a.name for a in catalog.pick("Paragon Photo")] == ["Paragon Photo"]
    with pytest.raises(ValueError):
        catalog.pick("Z,X")


def test_latest_release_reads_githubs_answer(fam):
    rel = releases.latest(catalog.BY_LETTER["Z"], fam.fetch)
    assert rel.version == "0.4.0" and rel.installer.endswith("/PR7-Z-Setup-0.4.0.exe")    # the setup, not the zip
    assert rel.size == len(fam.files["/PR7-Z-Setup-0.4.0.exe"]) and rel.notes == "## 0.4.0\n- Better PR7-Z."
    fam.release("PR7-Q", None)
    assert releases.latest(catalog.BY_LETTER["Q"], fam.fetch) is None          # 404: no release yet
    fam.broken.add("PR7-W")
    with pytest.raises(UpdateError):
        releases.latest(catalog.BY_LETTER["W"], fam.fetch)


def test_a_rate_limited_api_falls_back_to_the_web_pages(fam, monkeypatch, tmp_path):
    """GitHub's API answers 60 requests an hour per address; a survey asks for every app. Once it says "rate limit"
    the web pages stand in (and the API isn't asked again until it resets), so the list still shows updates."""
    from pr7u import updates
    monkeypatch.setattr(updates, "_api_rests_until", 0.0)
    fam.rate_limited = True
    fam.install("PR7-Z", "0.3.0")
    fam.release("PR7-Q", None)
    rows = {r.app.letter: r for r in releases.survey(fetch=fam.fetch, reader=fam.reader)}
    assert rows["Z"].state == "update" and rows["Z"].release.version == "0.4.0" and not rows["Z"].error
    assert rows["Z"].release.notes == "- Better PR7-Z." and rows["Q"].state == "unreleased"
    assert updates.api_resting()
    releases.install(rows["Z"], folder=str(tmp_path / "dl"), runner=fam.runner, reader=fam.reader)
    assert rows["Z"].installed.version == "0.4.0"       # no size on the pages: the download's own length is checked


def test_the_ci_token_goes_to_the_api_only(monkeypatch):
    seen = []

    class Resp:
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def read(self):
            return b""
    monkeypatch.setenv("PR7U_GITHUB_TOKEN", "t")
    monkeypatch.setattr(releases.urllib.request, "urlopen",
                        lambda req, timeout: seen.append((req.full_url, req.get_header("Authorization"))) or Resp())
    releases._fetch("https://api.github.com/repos/ARYEZ/Paragon-PR7-Z/releases/latest")
    releases._fetch("https://github.com/ARYEZ/Paragon-PR7-Z/releases/latest")
    assert seen[0][1] == "Bearer t" and seen[1][1] is None


def test_survey_states(fam):
    fam.install("PR7-Z", "0.3.0")       # older
    fam.install("PR7-E", "1.1.0")       # current
    fam.install("PR7-L", "0.8.0")       # newer than the release (a local build): not offered as an update
    fam.release("PR7-Q", None)
    fam.broken.add("PR7-F")
    rows = {r.app.letter: r for r in releases.survey(fetch=fam.fetch, reader=fam.reader)}
    assert {k: r.state for k, r in rows.items()} == {"Z": "update", "W": "new", "L": "current", "F": "error",
                                                       "E": "current", "R": "new", "P": "new", "M": "new",
                                                       "Q": "unreleased", "DU": "new", "CB": "new", "IS": "new", "PM": "new", "SM": "new", "HB": "new", "FS": "new", "AR": "new", "WM": "new", "HX": "new", "DB": "new", "UN": "new", "LN": "new", "HW": "new", "BK": "new", "TM": "new", "H": "new", "VE": "new", "FL": "new", "WP": "new", "PHOTO": "new"}
    assert rows["Z"].wanted and not rows["E"].wanted and "network down" in rows["F"].error


def test_install_downloads_and_runs_the_apps_own_setup_silently(fam, tmp_path):
    seen = []
    row = releases.survey([catalog.BY_LETTER["W"]], fetch=fam.fetch, reader=fam.reader)[0]
    got = releases.install(row, lambda *a: seen.append(a), folder=str(tmp_path / "dl"), runner=fam.runner,
                           reader=fam.reader)
    assert got.version == "0.3.0" and row.state == "current"
    args = fam.ran[0]
    assert Path(args[0]).name == "PR7-W-Setup-0.3.0.exe"
    assert args[1:5] == ["/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART", "/CLOSEAPPLICATIONS"]
    assert "/MERGETASKS=!replacenotepad" in args                     # first install: no UAC prompt mid-batch
    assert seen[-1] == ("install", 0, 0) and seen[-2][0] == "download" and seen[-2][1] == seen[-2][2]
    assert not (tmp_path / "dl").exists()                             # the downloaded setup is cleaned away
    fam.release("PR7-W", "0.3.1")
    row = releases.survey([catalog.BY_LETTER["W"]], fetch=fam.fetch, reader=fam.reader)[0]
    releases.install(row, runner=fam.runner, reader=fam.reader)
    assert "/MERGETASKS=!replacenotepad" not in fam.ran[1]          # an update keeps the earlier choices
    assert row.installed.version == "0.3.1"


def test_a_first_install_of_pr7_is_leaves_out_its_service(fam, tmp_path):
    row = releases.survey([catalog.BY_LETTER["IS"]], fetch=fam.fetch, reader=fam.reader)[0]
    releases.install(row, folder=str(tmp_path / "dl"), runner=fam.runner, reader=fam.reader)
    assert "/MERGETASKS=!service" in fam.ran[0]                        # its UAC prompt would stop the batch
    assert row.installed.version and row.state == "current"


def test_failures_say_what_went_wrong(fam):
    z = catalog.BY_LETTER["Z"]
    fam.short.add("PR7-Z")
    row = releases.survey([z], fetch=fam.fetch, reader=fam.reader)[0]
    with pytest.raises(UpdateError, match="incomplete"):
        releases.install(row, runner=fam.runner, reader=fam.reader)
    assert fam.ran == []                                              # a broken download is never run
    fam.short.clear(); fam.failing.add("PR7-Z")
    with pytest.raises(UpdateError, match="code 5"):
        releases.install(row, runner=fam.runner, reader=fam.reader)
    with pytest.raises(releases.Cancelled):
        releases.install(row, cancelled=lambda: True, runner=fam.runner, reader=fam.reader)


def test_uninstall_runs_the_uninstaller_quietly_and_waits_for_windows(fam):
    fam.install("PR7-M", "0.1.0")
    row = releases.survey([catalog.BY_LETTER["M"]], reader=fam.reader, online=False)[0]
    releases.uninstall(row, runner=fam.runner, reader=fam.reader)
    assert fam.ran[0] == [f"{fam.home}\\PR7-M\\unins000.exe", "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART"]
    assert row.installed is None
    # Inno's uninstaller returns before it's finished: the entry is watched until it goes
    fam.install("PR7-M", "0.1.0")
    row = releases.survey([catalog.BY_LETTER["M"]], reader=fam.reader, online=False)[0]
    ticks = []
    late = lambda args: 0                                             # noqa: E731 - returns at once, removes nothing
    releases.uninstall(row, runner=late, reader=fam.reader, wait=10,
                       sleep=lambda s: ticks.append(s) or (len(ticks) == 3 and fam.registry.clear()))
    assert len(ticks) == 3 and row.installed is None
    fam.install("PR7-M", "0.1.0")
    row = releases.survey([catalog.BY_LETTER["M"]], reader=fam.reader, online=False)[0]
    with pytest.raises(UpdateError, match="still lists"):
        releases.uninstall(row, runner=late, reader=fam.reader, wait=0)


def test_paragon_photo_installs_updates_and_uninstalls_with_msiexec(fam):
    """Paragon Photo (an MSI from ARYEZ/Paragon-Photo): per-user and quiet with msiexec; an update is the same command
    (MSI replaces the older copy by its UpgradeCode); uninstalling is msiexec /x with its ProductCode."""
    photo = catalog.BY_LETTER["PHOTO"]
    rel = releases.latest(photo, fam.fetch)
    assert rel.version == "0.23.1" and rel.installer.endswith("/paragon-photo-0.23.1-windows-x64.msi")
    row = releases.Row(photo, catalog.installed(photo, fam.reader), rel)
    assert row.state == "new"
    releases.install(row, runner=fam.runner, reader=fam.reader, opener=None)
    assert fam.ran[-1][:2] == ["msiexec", "/i"] and fam.ran[-1][2].endswith(".msi")
    assert fam.ran[-1][3:] == ["/qn", "/norestart", "MSIINSTALLPERUSER=1"]
    assert row.installed.version == "0.23.1" and row.installed.extra["product"] == fam.PHOTO_PRODUCT
    fam.release("Photo", "0.24.0")
    row = releases.Row(photo, catalog.installed(photo, fam.reader), releases.latest(photo, fam.fetch))
    assert row.state == "update"
    releases.install(row, runner=fam.runner, reader=fam.reader)
    assert row.installed.version == "0.24.0" and fam.ran[-1][:2] == ["msiexec", "/i"]
    releases.uninstall(row, runner=fam.runner, reader=fam.reader, sleep=lambda s: None)
    assert fam.ran[-1] == ["msiexec", "/x", fam.PHOTO_PRODUCT, "/qn", "/norestart"]
    assert catalog.installed(photo, fam.reader) is None


def test_msi_entry_found_by_upgrade_code_or_name():
    """Windows Installer keeps an MSI's products under the UpgradeCode's packed form; the uninstall entry is by
    ProductCode. Found that way, or by the name it shows when the entry sits somewhere unexpected."""
    upgrade = family.MSI_APPS["Paragon Photo"][0]
    assert family.packed(upgrade) == "162655939FBE1B545A897099DC350323" and family.unpacked(family.packed(upgrade)) == upgrade
    product = "{0A1B2C3D-4E5F-4061-8273-94A5B6C7D8E9}"
    entry = {"DisplayName": "Paragon Photo", "DisplayVersion": "0.23.1", "InstallLocation": "",
             "UninstallString": f"MsiExec.exe /X{product}"}
    keys = {("HKCU", "Software\\Microsoft\\Installer\\UpgradeCodes\\" + family.packed(upgrade)): [family.packed(product)],
            ("HKCU", "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\" + product): entry}

    def reader(hive, key, what=None):
        return keys.get((hive, key))
    assert family.msi_entry("Paragon Photo", reader) == {"ProductCode": product, **entry}
    by_name = {("HKLM", "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Uninstall"): [product, "Other"],
               ("HKLM", "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\" + product): entry}
    assert family.msi_entry("Paragon Photo", lambda h, k, w=None: by_name.get((h, k)))["ProductCode"] == product
    assert family.msi_entry("Paragon Photo", lambda *a: None) is None
    assert family.msi_entry("PR7-Z") is None
