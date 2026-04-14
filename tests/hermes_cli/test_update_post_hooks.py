from pathlib import Path
from unittest.mock import MagicMock, patch

from hermes_cli.main import _run_local_post_update_hooks


def test_run_local_post_update_hooks_prefers_env_override(tmp_path, monkeypatch):
    hook = tmp_path / "hook.py"
    hook.write_text("print('ok')", encoding="utf-8")
    monkeypatch.setenv("HERMES_POST_UPDATE_HOOK", str(hook))

    with patch("hermes_cli.main.subprocess.run") as mock_run:
        mock_run.return_value = MagicMock(returncode=0, stdout="", stderr="")
        with patch.object(
            Path,
            "exists",
            autospec=True,
            side_effect=lambda self: str(self) in {
                str(hook),
                "/docker/openclaw-source/data/workspace/scripts/apply_alex_discord_customizations.py",
            },
        ):
            ran = _run_local_post_update_hooks()

    assert ran == [str(hook), "/docker/openclaw-source/data/workspace/scripts/apply_alex_discord_customizations.py"]
    first_args = mock_run.call_args_list[0][0][0]
    assert first_args[-2:] == [str(hook), "--quiet"]


def test_run_local_post_update_hooks_uses_default_workspace_script(monkeypatch):
    monkeypatch.delenv("HERMES_POST_UPDATE_HOOK", raising=False)
    default_hook = Path("/docker/openclaw-source/data/workspace/scripts/apply_alex_discord_customizations.py")

    with patch("hermes_cli.main.Path.exists", return_value=True), patch("hermes_cli.main.subprocess.run") as mock_run:
        mock_run.return_value = MagicMock(returncode=0, stdout="", stderr="")
        ran = _run_local_post_update_hooks()

    assert ran == [str(default_hook)]
    args = mock_run.call_args[0][0]
    assert args[-2:] == [str(default_hook), "--quiet"]
