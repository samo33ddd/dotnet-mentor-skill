#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import os
import subprocess
import sys
import zipfile
from pathlib import Path


DEFAULT_ROOT = Path(__file__).resolve().parents[1]
FIXED_TIMESTAMP = (2020, 1, 1, 0, 0, 0)
IGNORED_NAMES = {".DS_Store"}
SAFE_ROOT_FILES = {
    ".editorconfig",
    ".gitattributes",
    ".gitignore",
    "CHANGELOG.md",
    "CONTRIBUTING.md",
    "LICENSE",
    "README.en.md",
    "README.md",
    "SECURITY.md",
    "VERSION",
    "requirements-dev.txt",
}
SAFE_ROOT_DIRECTORIES = {".githooks", ".github", "docs", "evals", "scripts", "skills", "tests"}


def reject_symbolic_link(path: Path, root: Path) -> None:
    if path.is_symlink():
        raise ValueError(f"Refusing to package symbolic link: {path.relative_to(root)}")


def tracked_files(root: Path) -> list[Path]:
    result = subprocess.run(
        ["git", "ls-files", "-z"],
        cwd=root,
        capture_output=True,
        check=False,
    )
    if result.returncode != 0 or not result.stdout:
        return []
    files: list[Path] = []
    for raw_relative in result.stdout.split(b"\0"):
        if not raw_relative:
            continue
        relative = Path(os.fsdecode(raw_relative))
        original_path = root / relative
        reject_symbolic_link(original_path, root)
        path = original_path.resolve(strict=False)
        try:
            path.relative_to(root)
        except ValueError as error:
            raise ValueError(f"Tracked path escapes repository: {relative}") from error
        if not original_path.is_file():
            raise ValueError(f"Tracked file is missing: {relative}")
        files.append(original_path)
    return sorted(files)


def safe_initial_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for name in sorted(SAFE_ROOT_FILES):
        path = root / name
        if path.is_file():
            reject_symbolic_link(path, root)
            files.append(path)
    for directory_name in sorted(SAFE_ROOT_DIRECTORIES):
        directory = root / directory_name
        if not directory.is_dir():
            continue
        reject_symbolic_link(directory, root)
        for path in sorted(directory.rglob("*")):
            if path.is_symlink():
                reject_symbolic_link(path, root)
            if path.is_file() and path.name not in IGNORED_NAMES and "__pycache__" not in path.parts:
                files.append(path)
    return sorted(set(files))


def repository_files(root: Path) -> list[Path]:
    files = tracked_files(root)
    return files if files else safe_initial_files(root)


def write_archive(archive_path: Path, entries: list[tuple[Path, str]], root: Path) -> None:
    archive_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for source, archive_name in sorted(entries, key=lambda item: item[1]):
            reject_symbolic_link(source, root)
            info = zipfile.ZipInfo(archive_name, FIXED_TIMESTAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            mode = 0o755 if os.access(source, os.X_OK) else 0o644
            info.external_attr = (0o100000 | mode) << 16
            info.create_system = 3
            archive.writestr(info, source.read_bytes(), compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)


def write_checksum(path: Path) -> None:
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    path.with_suffix(path.suffix + ".sha256").write_text(f"{digest}  {path.name}\n", encoding="utf-8")


def build(root: Path, output_directory: Path) -> list[Path]:
    root = root.resolve()
    version = (root / "VERSION").read_text(encoding="utf-8").strip()
    output_directory.mkdir(parents=True, exist_ok=True)

    full_archive = output_directory / f"dotnet-mentor-{version}.zip"
    russian_archive = output_directory / f"dotnet-mentor-ru-{version}.zip"
    english_archive = output_directory / f"dotnet-mentor-en-{version}.zip"

    source_files = repository_files(root)
    full_entries = [
        (path, f"dotnet-mentor-{version}/{path.relative_to(root).as_posix()}")
        for path in source_files
    ]

    russian_directory = root / "skills" / "dotnet-mentor"
    russian_entries = [
        (path, f"dotnet-mentor/{path.relative_to(russian_directory).as_posix()}")
        for path in source_files
        if path.is_relative_to(russian_directory)
    ]
    russian_entries.extend(
        [
            (root / "LICENSE", "dotnet-mentor/LICENSE"),
            (root / "VERSION", "dotnet-mentor/VERSION"),
        ]
    )

    english_directory = root / "skills" / "dotnet-mentor-en"
    english_entries = [
        (path, f"dotnet-mentor-en/{path.relative_to(english_directory).as_posix()}")
        for path in source_files
        if path.is_relative_to(english_directory)
    ]
    english_entries.extend(
        [
            (root / "LICENSE", "dotnet-mentor-en/LICENSE"),
            (root / "VERSION", "dotnet-mentor-en/VERSION"),
        ]
    )

    for archive, entries in (
        (full_archive, full_entries),
        (russian_archive, russian_entries),
        (english_archive, english_entries),
    ):
        write_archive(archive, entries, root)
        write_checksum(archive)
        print(archive)

    return [full_archive, russian_archive, english_archive]


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build deterministic dotnet-mentor release archives")
    parser.add_argument("--root", default=DEFAULT_ROOT, type=Path)
    parser.add_argument("--output-dir", default=DEFAULT_ROOT / "dist", type=Path)
    return parser.parse_args()


def main() -> int:
    arguments = parse_arguments()
    try:
        build(arguments.root, arguments.output_dir.resolve())
    except (OSError, ValueError, zipfile.BadZipFile) as error:
        print(f"Build failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
