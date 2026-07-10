#!/usr/bin/env python3
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path


PREVIOUS_HOOKS_KEY = "dotnet-mentor.previoushookspath"
UNSET_SENTINEL = "__dotnet_mentor_unset__"


def git_root() -> Path:
    result = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"],
        text=True,
        capture_output=True,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError("Run this command inside a Git repository")
    return Path(result.stdout.strip()).resolve()


def get_config(root: Path, key: str) -> str | None:
    result = subprocess.run(
        ["git", "config", "--local", "--get", key],
        cwd=root,
        text=True,
        capture_output=True,
        check=False,
    )
    return result.stdout.strip() if result.returncode == 0 else None


def configure(remove: bool) -> None:
    root = git_root()
    hooks_directory = root / ".githooks"
    current_hooks = get_config(root, "core.hooksPath")
    previous_hooks = get_config(root, PREVIOUS_HOOKS_KEY)

    if remove:
        if previous_hooks == UNSET_SENTINEL:
            subprocess.run(["git", "config", "--local", "--unset-all", "core.hooksPath"], cwd=root, check=False)
        elif previous_hooks:
            subprocess.run(
                ["git", "config", "--local", "core.hooksPath", previous_hooks],
                cwd=root,
                check=True,
            )
        elif current_hooks == ".githooks":
            subprocess.run(["git", "config", "--local", "--unset-all", "core.hooksPath"], cwd=root, check=False)
        subprocess.run(["git", "config", "--local", "--unset-all", PREVIOUS_HOOKS_KEY], cwd=root, check=False)
        print("Local Git hooks disabled and previous hooks path restored")
        return

    if not hooks_directory.is_dir():
        raise RuntimeError(f"Missing hooks directory: {hooks_directory}")
    for hook in hooks_directory.iterdir():
        if hook.is_file():
            hook.chmod(hook.stat().st_mode | 0o111)

    if current_hooks != ".githooks" and previous_hooks is None:
        stored_value = current_hooks if current_hooks else UNSET_SENTINEL
        subprocess.run(
            ["git", "config", "--local", PREVIOUS_HOOKS_KEY, stored_value],
            cwd=root,
            check=True,
        )
    subprocess.run(["git", "config", "--local", "core.hooksPath", ".githooks"], cwd=root, check=True)
    print("Local Git hooks enabled from .githooks")


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Enable or remove repository-local Git hooks")
    parser.add_argument("--remove", action="store_true")
    return parser.parse_args()


def main() -> int:
    arguments = parse_arguments()
    try:
        configure(arguments.remove)
    except (OSError, RuntimeError, subprocess.CalledProcessError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
