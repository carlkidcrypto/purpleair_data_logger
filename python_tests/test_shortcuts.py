"""Unit tests for Desktop and Start Menu shortcut creation (`install-shortcuts`)."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock, patch

from purpleair_data_logger import cli, shortcuts


def test_resolve_gui_python_prefers_pythonw_on_windows(tmp_path: Path) -> None:
    py = tmp_path / "python.exe"
    pyw = tmp_path / "pythonw.exe"
    py.write_bytes(b"")
    pyw.write_bytes(b"")

    assert shortcuts.resolve_gui_python(executable=py, platform="win32") == pyw
    assert shortcuts.resolve_gui_python(executable=py, platform="linux") == py


def test_build_windows_shortcut_script_uses_pythonw_and_icon(tmp_path: Path) -> None:
    script = shortcuts.build_windows_shortcut_script(
        target_exe=tmp_path / "pythonw.exe",
        arguments="-m purpleair_data_logger.cli gui --frontend tk",
        working_dir=tmp_path / "PurpleAirDataLogger",
        icon_path=tmp_path / "app_icon.ico",
        desktop=True,
        start_menu=True,
    )
    assert "WScript.Shell" in script
    assert "PurpleAir Data Logger.lnk" in script
    assert "-m purpleair_data_logger.cli gui --frontend tk" in script
    assert "app_icon.ico,0" in script
    assert "GetFolderPath('Desktop')" in script
    assert "Start Menu\\Programs" in script


def test_install_shortcuts_windows_invokes_powershell(tmp_path: Path) -> None:
    fake_proc = MagicMock(
        stdout="C:\\Users\\test\\Desktop\\PurpleAir Data Logger.lnk\n"
    )
    with patch.object(shortcuts.subprocess, "run", return_value=fake_proc) as mock_run:
        created = shortcuts.install_shortcuts(
            frontend="tk",
            desktop=True,
            start_menu=True,
            platform="win32",
            executable=tmp_path / "python.exe",
            home_dir=tmp_path,
        )
    assert created == ["C:\\Users\\test\\Desktop\\PurpleAir Data Logger.lnk"]
    assert mock_run.called
    cmd = mock_run.call_args.args[0]
    assert cmd[0] == "powershell.exe"


def test_install_shortcuts_linux_creates_desktop_entries(tmp_path: Path) -> None:
    created = shortcuts.install_shortcuts(
        frontend="web",
        desktop=True,
        start_menu=True,
        platform="linux",
        executable=Path("/usr/bin/python3"),
        home_dir=tmp_path,
    )
    assert len(created) == 2
    for path_str in created:
        p = Path(path_str)
        assert p.is_file()
        text = p.read_text(encoding="utf-8")
        assert "Name=PurpleAir Data Logger" in text
        assert "-m purpleair_data_logger.cli gui --frontend web" in text


def test_install_shortcuts_windows_dry_run_skips_powershell(tmp_path: Path) -> None:
    with patch.object(shortcuts.subprocess, "run") as mock_run:
        planned = shortcuts.install_shortcuts(
            dry_run=True,
            platform="win32",
            executable=tmp_path / "python.exe",
            home_dir=tmp_path,
        )
    assert [entry.split(" -> ")[0] for entry in planned] == [
        "<Desktop>\\PurpleAir Data Logger.lnk",
        "<StartMenu>\\PurpleAir Data Logger.lnk",
    ]
    mock_run.assert_not_called()


def test_install_shortcuts_with_no_targets_does_nothing(tmp_path: Path) -> None:
    with patch.object(shortcuts.subprocess, "run") as mock_run:
        created = shortcuts.install_shortcuts(
            desktop=False, start_menu=False, platform="win32", home_dir=tmp_path
        )
    assert created == []
    mock_run.assert_not_called()


def test_cli_forwards_install_shortcuts_arguments() -> None:
    with patch.object(shortcuts, "main", return_value=7) as mock_main:
        rc = cli.main(["install-shortcuts", "--dry-run"])
    assert rc == 7
    mock_main.assert_called_once_with(["--dry-run"])


def test_install_shortcuts_cli_dry_run(capsys) -> None:
    rc = shortcuts.main(["--dry-run", "--frontend", "tk"])
    assert rc == 0
    out = capsys.readouterr().out
    assert "[dry-run]" in out
