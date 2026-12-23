"""How the scripts start the Claude Code CLI.

The CLI runs under the account whose config folder the calling environment names:
CLAUDE_CONFIG_DIR if it is set, otherwise the default folder of the CLI (~/.claude). The scripts
never switch accounts. The study ran every session under 1 subscription account. HR_CLAUDE may
point to the CLI executable; otherwise `claude` is looked up on PATH.

    import claude_cli
    subprocess.run(claude_cli.claude_argv("-p", "--model", m), env=claude_cli.claude_env(), ...)
"""
import os
import shutil
from pathlib import Path


def config_dir():
    return Path(os.environ.get("CLAUDE_CONFIG_DIR") or (Path.home() / ".claude"))


def account():
    """A label of the account in use: the name of its config folder."""
    return config_dir().name


def claude_env(base=None):
    env = dict(os.environ if base is None else base)
    env["CLAUDE_CONFIG_DIR"] = str(config_dir())
    return env


def claude_exe():
    return os.environ.get("HR_CLAUDE") or shutil.which("claude") or "claude"


def claude_argv(*args):
    return [claude_exe(), *args]
