from __future__ import annotations

import hashlib
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
VERSION = (ROOT / "VERSION").read_text(encoding="utf-8").strip()


def run_script(name: str, *arguments: str, cwd: Path = ROOT) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(ROOT / "scripts" / name), *arguments],
        cwd=cwd,
        text=True,
        capture_output=True,
        check=False,
    )


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    digest.update(path.read_bytes())
    return digest.hexdigest()


class RepositoryToolsTests(unittest.TestCase):
    def test_validator_accepts_repository(self) -> None:
        result = run_script("validate_skill.py", str(ROOT), "--strict")

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("PASS", result.stdout)

    def test_validator_rejects_skill_without_name(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary_root = Path(temporary_directory) / "repository"
            shutil.copytree(ROOT, temporary_root, ignore=shutil.ignore_patterns(".git", "dist", "__pycache__"))
            skill_file = temporary_root / "skills" / "dotnet-mentor" / "SKILL.md"
            skill_file.write_text(
                skill_file.read_text(encoding="utf-8").replace("name: dotnet-mentor\n", "", 1),
                encoding="utf-8",
            )

            result = run_script("validate_skill.py", str(temporary_root), "--strict")

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("name", result.stdout + result.stderr)

    def test_validator_rejects_broken_relative_link(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary_root = Path(temporary_directory) / "repository"
            shutil.copytree(ROOT, temporary_root, ignore=shutil.ignore_patterns(".git", "dist", "__pycache__"))
            readme = temporary_root / "README.md"
            readme.write_text(
                readme.read_text(encoding="utf-8") + "\n[Broken](missing-file.md)\n",
                encoding="utf-8",
            )

            result = run_script("validate_skill.py", str(temporary_root), "--strict")

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Broken relative link", result.stdout + result.stderr)

    def test_validator_rejects_invalid_yaml(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary_root = Path(temporary_directory) / "repository"
            shutil.copytree(ROOT, temporary_root, ignore=shutil.ignore_patterns(".git", "dist", "__pycache__"))
            metadata = temporary_root / "skills" / "dotnet-mentor" / "agents" / "openai.yaml"
            metadata.write_text("interface: [\n", encoding="utf-8")

            result = run_script("validate_skill.py", str(temporary_root), "--strict")

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Invalid YAML", result.stdout + result.stderr)

    def test_validator_rejects_duplicate_eval_id(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary_root = Path(temporary_directory) / "repository"
            shutil.copytree(ROOT, temporary_root, ignore=shutil.ignore_patterns(".git", "dist", "__pycache__"))
            eval_file = temporary_root / "evals" / "cases.ru.yaml"
            eval_file.write_text(
                eval_file.read_text(encoding="utf-8").replace(
                    "id: do-not-activate-production",
                    "id: activate-beginner",
                    1,
                ),
                encoding="utf-8",
            )

            result = run_script("validate_skill.py", str(temporary_root), "--strict")

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("duplicate ids", result.stdout + result.stderr)

    def test_validator_rejects_issue_form_item_without_id(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary_root = Path(temporary_directory) / "repository"
            shutil.copytree(ROOT, temporary_root, ignore=shutil.ignore_patterns(".git", "dist", "__pycache__"))
            issue_form = (
                temporary_root
                / "skills"
                / "dotnet-mentor"
                / "assets"
                / "github"
                / "ISSUE_TEMPLATE"
                / "learning-task.yml"
            )
            issue_form.write_text(
                issue_form.read_text(encoding="utf-8").replace("    id: topic\n", "", 1),
                encoding="utf-8",
            )

            result = run_script("validate_skill.py", str(temporary_root), "--strict")

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("missing id", result.stdout + result.stderr)

    def test_validator_rejects_stale_resource_review_date(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary_root = Path(temporary_directory) / "repository"
            shutil.copytree(ROOT, temporary_root, ignore=shutil.ignore_patterns(".git", "dist", "__pycache__"))
            resources = temporary_root / "skills" / "dotnet-mentor" / "references" / "resources.md"
            resources.write_text(
                resources.read_text(encoding="utf-8").replace(
                    "last_verified: 2026-07-10",
                    "last_verified: 2020-01-01",
                    1,
                ),
                encoding="utf-8",
            )

            result = run_script("validate_skill.py", str(temporary_root), "--strict")

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("resource review date is stale", result.stdout + result.stderr)

    def test_validator_rejects_pip_cache_without_dependency_path(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary_root = Path(temporary_directory) / "repository"
            shutil.copytree(ROOT, temporary_root, ignore=shutil.ignore_patterns(".git", "dist", "__pycache__"))
            workflow = temporary_root / ".github" / "workflows" / "validate.yml"
            workflow.write_text(
                workflow.read_text(encoding="utf-8").replace(
                    "          cache-dependency-path: requirements-dev.txt\n",
                    "",
                    1,
                ),
                encoding="utf-8",
            )

            result = run_script("validate_skill.py", str(temporary_root), "--strict")

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("pip cache requires cache-dependency-path", result.stdout + result.stderr)

    def test_builder_creates_reproducible_safe_archives(self) -> None:
        with tempfile.TemporaryDirectory() as first_directory, tempfile.TemporaryDirectory() as second_directory:
            first_output = Path(first_directory)
            second_output = Path(second_directory)

            first = run_script("build_release.py", "--output-dir", str(first_output))
            second = run_script("build_release.py", "--output-dir", str(second_output))

            self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
            self.assertEqual(second.returncode, 0, second.stdout + second.stderr)

            expected_names = {
                f"dotnet-mentor-{VERSION}.zip",
                f"dotnet-mentor-ru-{VERSION}.zip",
                f"dotnet-mentor-en-{VERSION}.zip",
            }
            self.assertEqual({path.name for path in first_output.glob("*.zip")}, expected_names)
            self.assertEqual({path.name for path in second_output.glob("*.zip")}, expected_names)

            for name in expected_names:
                first_archive = first_output / name
                second_archive = second_output / name
                self.assertEqual(sha256(first_archive), sha256(second_archive))

                with zipfile.ZipFile(first_archive) as archive:
                    members = archive.namelist()
                    self.assertTrue(members)
                    self.assertTrue(all(not member.startswith(("/", "../")) for member in members))
                    self.assertFalse(any("/.git/" in member or "/.DS_Store" in member for member in members))
                    if "-ru-" in name:
                        self.assertIn("dotnet-mentor/LICENSE", members)
                        self.assertIn("dotnet-mentor/VERSION", members)
                    if "-en-" in name:
                        self.assertIn("dotnet-mentor-en/LICENSE", members)
                        self.assertIn("dotnet-mentor-en/VERSION", members)

    def test_hook_installer_enables_and_removes_repository_hooks(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            repository = Path(temporary_directory) / "repository"
            repository.mkdir()
            subprocess.run(["git", "init", "-b", "main"], cwd=repository, check=True, capture_output=True)
            shutil.copytree(ROOT / ".githooks", repository / ".githooks")

            enabled = run_script("install_hooks.py", cwd=repository)
            configured = subprocess.run(
                ["git", "config", "--local", "--get", "core.hooksPath"],
                cwd=repository,
                text=True,
                capture_output=True,
                check=False,
            )
            removed = run_script("install_hooks.py", "--remove", cwd=repository)
            after_remove = subprocess.run(
                ["git", "config", "--local", "--get", "core.hooksPath"],
                cwd=repository,
                text=True,
                capture_output=True,
                check=False,
            )

        self.assertEqual(enabled.returncode, 0, enabled.stdout + enabled.stderr)
        self.assertEqual(configured.stdout.strip(), ".githooks")
        self.assertEqual(removed.returncode, 0, removed.stdout + removed.stderr)
        self.assertNotEqual(after_remove.returncode, 0)

    def test_hook_installer_restores_previous_hooks_path(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            repository = Path(temporary_directory) / "repository"
            repository.mkdir()
            subprocess.run(["git", "init", "-b", "main"], cwd=repository, check=True, capture_output=True)
            shutil.copytree(ROOT / ".githooks", repository / ".githooks")
            subprocess.run(
                ["git", "config", "--local", "core.hooksPath", "custom-hooks"],
                cwd=repository,
                check=True,
            )

            enabled = run_script("install_hooks.py", cwd=repository)
            removed = run_script("install_hooks.py", "--remove", cwd=repository)
            restored = subprocess.run(
                ["git", "config", "--local", "--get", "core.hooksPath"],
                cwd=repository,
                text=True,
                capture_output=True,
                check=False,
            )

        self.assertEqual(enabled.returncode, 0, enabled.stdout + enabled.stderr)
        self.assertEqual(removed.returncode, 0, removed.stdout + removed.stderr)
        self.assertEqual(restored.stdout.strip(), "custom-hooks")

    def test_release_tag_must_match_version(self) -> None:
        matching = run_script("check_release_tag.py", f"v{VERSION}")
        mismatching = run_script("check_release_tag.py", "v999.0.0")

        self.assertEqual(matching.returncode, 0, matching.stdout + matching.stderr)
        self.assertNotEqual(mismatching.returncode, 0)
        self.assertIn("does not match VERSION", mismatching.stdout + mismatching.stderr)

    def test_full_archive_excludes_untracked_files(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory, tempfile.TemporaryDirectory() as output_directory:
            temporary_root = Path(temporary_directory) / "repository"
            shutil.copytree(ROOT, temporary_root, ignore=shutil.ignore_patterns(".git", "dist", "__pycache__"))
            subprocess.run(["git", "init", "-b", "main"], cwd=temporary_root, check=True, capture_output=True)
            subprocess.run(["git", "add", "."], cwd=temporary_root, check=True, capture_output=True)
            (temporary_root / ".env").write_text("SECRET=do-not-package\n", encoding="utf-8")
            (temporary_root / "skills" / "dotnet-mentor" / "private-note.txt").write_text(
                "do not package\n",
                encoding="utf-8",
            )
            (temporary_root / "skills" / "dotnet-mentor-en" / "private-note.txt").write_text(
                "do not package\n",
                encoding="utf-8",
            )

            result = subprocess.run(
                [
                    sys.executable,
                    str(temporary_root / "scripts" / "build_release.py"),
                    "--root",
                    str(temporary_root),
                    "--output-dir",
                    output_directory,
                ],
                cwd=temporary_root,
                text=True,
                capture_output=True,
                check=False,
            )

            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            archive_path = Path(output_directory) / f"dotnet-mentor-{VERSION}.zip"
            with zipfile.ZipFile(archive_path) as archive:
                self.assertFalse(any(member.endswith("/.env") for member in archive.namelist()))
            for archive_name in (f"dotnet-mentor-ru-{VERSION}.zip", f"dotnet-mentor-en-{VERSION}.zip"):
                with zipfile.ZipFile(Path(output_directory) / archive_name) as archive:
                    self.assertFalse(any(member.endswith("/private-note.txt") for member in archive.namelist()))

    def test_builder_rejects_tracked_symbolic_link(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory, tempfile.TemporaryDirectory() as output_directory:
            temporary_root = Path(temporary_directory) / "repository"
            shutil.copytree(ROOT, temporary_root, ignore=shutil.ignore_patterns(".git", "dist", "__pycache__"))
            subprocess.run(["git", "init", "-b", "main"], cwd=temporary_root, check=True, capture_output=True)
            (temporary_root / "external-link.txt").symlink_to("/etc/hosts")
            subprocess.run(["git", "add", "."], cwd=temporary_root, check=True, capture_output=True)

            result = subprocess.run(
                [
                    sys.executable,
                    str(temporary_root / "scripts" / "build_release.py"),
                    "--root",
                    str(temporary_root),
                    "--output-dir",
                    output_directory,
                ],
                cwd=temporary_root,
                text=True,
                capture_output=True,
                check=False,
            )

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("symbolic link", result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
