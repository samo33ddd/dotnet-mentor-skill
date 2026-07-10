#!/usr/bin/env python3
from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any

import yaml


REQUIRED_ROOT_FILES = {
    "README.md",
    "README.en.md",
    "VERSION",
    "CHANGELOG.md",
    "CONTRIBUTING.md",
    "SECURITY.md",
    "LICENSE",
    "requirements-dev.txt",
    "scripts/check_release_tag.py",
}

REQUIRED_SKILL_FILES = {
    "SKILL.md",
    "agents/openai.yaml",
    "references/course-map.md",
    "references/integrations.md",
    "references/learning-system.md",
    "references/pedagogy.md",
    "references/resources.md",
    "references/roadmap.md",
    "references/safety.md",
    "references/state-model.md",
    "references/task-design.md",
    "assets/templates.md",
    "assets/github/PULL_REQUEST_TEMPLATE.md",
    "assets/github/ISSUE_TEMPLATE/learning-task.yml",
    "assets/github/ISSUE_TEMPLATE/exercise.yml",
    "assets/github/ISSUE_TEMPLATE/debug-lab.yml",
    "assets/github/ISSUE_TEMPLATE/work-ticket.yml",
    "assets/github/ISSUE_TEMPLATE/boss-challenge.yml",
}

EXPECTED_README_FIRST_LINE = (
    "> Мой личный навык для изучения .NET-разработки, созданный с учётом моих "
    "целей, предпочтений и желаемого формата обучения."
)

MARKDOWN_LINK = re.compile(r"!?(?:\[[^\]]*\])\(([^)]+)\)")
SEMVER = re.compile(r"^\d+\.\d+\.\d+$")
SKILL_NAME = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


@dataclass
class Finding:
    level: str
    message: str


class Validator:
    def __init__(self, root: Path, strict: bool) -> None:
        self.root = root.resolve()
        self.strict = strict
        self.findings: list[Finding] = []

    def error(self, message: str) -> None:
        self.findings.append(Finding("ERROR", message))

    def warning(self, message: str) -> None:
        self.findings.append(Finding("WARNING", message))

    def load_yaml(self, path: Path) -> Any:
        try:
            return yaml.safe_load(path.read_text(encoding="utf-8"))
        except (OSError, yaml.YAMLError) as error:
            self.error(f"Invalid YAML in {path.relative_to(self.root)}: {error}")
            return None

    def validate(self) -> bool:
        self.validate_root()
        skill_paths = [self.root / "skills" / "dotnet-mentor", self.root / "skills" / "dotnet-mentor-en"]
        for skill_path in skill_paths:
            self.validate_skill(skill_path)
        self.validate_skill_parity(*skill_paths)
        self.validate_evals()
        self.validate_workflows()
        self.validate_markdown()
        self.validate_repository_hygiene()

        errors = [finding for finding in self.findings if finding.level == "ERROR"]
        warnings = [finding for finding in self.findings if finding.level == "WARNING"]
        for finding in self.findings:
            print(f"{finding.level}: {finding.message}")

        if errors or (self.strict and warnings):
            print(f"FAIL ({len(errors)} errors, {len(warnings)} warnings)")
            return False

        print(f"PASS ({len(warnings)} warnings)")
        return True

    def validate_root(self) -> None:
        for relative_path in sorted(REQUIRED_ROOT_FILES):
            if not (self.root / relative_path).is_file():
                self.error(f"Missing repository file: {relative_path}")

        version_path = self.root / "VERSION"
        if version_path.is_file():
            version = version_path.read_text(encoding="utf-8").strip()
            if not SEMVER.fullmatch(version):
                self.error("VERSION must contain semantic version X.Y.Z")
            changelog = self.root / "CHANGELOG.md"
            if changelog.is_file() and version not in changelog.read_text(encoding="utf-8"):
                self.error(f"CHANGELOG.md does not mention VERSION {version}")

        readme = self.root / "README.md"
        if readme.is_file():
            first_line = readme.read_text(encoding="utf-8").splitlines()[0]
            if first_line != EXPECTED_README_FIRST_LINE:
                self.error("README.md must start with the required personal-skill statement")

    def validate_skill(self, skill_path: Path) -> None:
        label = skill_path.relative_to(self.root)
        if not skill_path.is_dir():
            self.error(f"Missing skill directory: {label}")
            return

        actual_files = {
            path.relative_to(skill_path).as_posix()
            for path in skill_path.rglob("*")
            if path.is_file() and path.name != ".DS_Store"
        }
        for relative_path in sorted(REQUIRED_SKILL_FILES - actual_files):
            self.error(f"Missing skill file in {label}: {relative_path}")

        skill_file = skill_path / "SKILL.md"
        if not skill_file.is_file():
            return
        metadata, body = self.parse_frontmatter(skill_file)
        if metadata is None:
            return

        allowed_fields = {"name", "description"}
        extra_fields = set(metadata) - allowed_fields
        missing_fields = allowed_fields - set(metadata)
        if missing_fields:
            self.error(f"{label}/SKILL.md missing frontmatter fields: {', '.join(sorted(missing_fields))}")
        if extra_fields:
            self.error(f"{label}/SKILL.md has unsupported frontmatter fields: {', '.join(sorted(extra_fields))}")

        name = metadata.get("name")
        description = metadata.get("description")
        if not isinstance(name, str) or not SKILL_NAME.fullmatch(name):
            self.error(f"{label}/SKILL.md has invalid name")
        elif name != skill_path.name:
            self.error(f"Skill folder {skill_path.name} must match frontmatter name {name}")
        if not isinstance(description, str) or not description.strip():
            self.error(f"{label}/SKILL.md has empty description")

        for reference in sorted((skill_path / "references").glob("*.md")):
            relative_reference = reference.relative_to(skill_path).as_posix()
            if relative_reference not in body:
                self.error(f"{label}/SKILL.md does not route to {relative_reference}")

        openai_path = skill_path / "agents" / "openai.yaml"
        if openai_path.is_file():
            openai = self.load_yaml(openai_path)
            interface = openai.get("interface") if isinstance(openai, dict) else None
            if not isinstance(interface, dict):
                self.error(f"{label}/agents/openai.yaml must contain interface")
            else:
                for field in ("display_name", "short_description", "default_prompt"):
                    if not isinstance(interface.get(field), str) or not interface[field].strip():
                        self.error(f"{label}/agents/openai.yaml missing interface.{field}")
                short_description = interface.get("short_description", "")
                if isinstance(short_description, str) and not 25 <= len(short_description) <= 64:
                    self.error(f"{label}/agents/openai.yaml short_description must be 25–64 characters")
                default_prompt = interface.get("default_prompt", "")
                if isinstance(name, str) and isinstance(default_prompt, str) and f"${name}" not in default_prompt:
                    self.error(f"{label}/agents/openai.yaml default_prompt must mention ${name}")

        issue_directory = skill_path / "assets" / "github" / "ISSUE_TEMPLATE"
        for issue_form in sorted(issue_directory.glob("*.yml")):
            self.validate_issue_form(issue_form)
        self.validate_resource_date(skill_path / "references" / "resources.md")

    def parse_frontmatter(self, path: Path) -> tuple[dict[str, Any] | None, str]:
        text = path.read_text(encoding="utf-8")
        if not text.startswith("---\n"):
            self.error(f"{path.relative_to(self.root)} must start with YAML frontmatter")
            return None, text
        closing = text.find("\n---\n", 4)
        if closing == -1:
            self.error(f"{path.relative_to(self.root)} has unclosed YAML frontmatter")
            return None, text
        try:
            metadata = yaml.safe_load(text[4:closing])
        except yaml.YAMLError as error:
            self.error(f"Invalid frontmatter in {path.relative_to(self.root)}: {error}")
            return None, text
        if not isinstance(metadata, dict):
            self.error(f"{path.relative_to(self.root)} frontmatter must be a mapping")
            return None, text
        return metadata, text[closing + 5 :]

    def validate_issue_form(self, path: Path) -> None:
        form = self.load_yaml(path)
        relative = path.relative_to(self.root)
        if not isinstance(form, dict):
            return
        for field in ("name", "description", "body"):
            if field not in form:
                self.error(f"{relative} missing {field}")
        body = form.get("body")
        if not isinstance(body, list):
            return
        seen_ids: set[str] = set()
        for index, item in enumerate(body):
            if not isinstance(item, dict):
                self.error(f"{relative} body[{index}] must be a mapping")
                continue
            item_type = item.get("type")
            item_id = item.get("id")
            if item_type != "markdown" and not isinstance(item_id, str):
                self.error(f"{relative} body[{index}] missing id")
            if isinstance(item_id, str):
                if item_id in seen_ids:
                    self.error(f"{relative} contains duplicate id {item_id}")
                seen_ids.add(item_id)

    def validate_resource_date(self, path: Path) -> None:
        if not path.is_file():
            return
        metadata, _ = self.parse_frontmatter(path)
        if metadata is None:
            return
        reviewed = metadata.get("last_verified")
        if isinstance(reviewed, str):
            try:
                reviewed = date.fromisoformat(reviewed)
            except ValueError:
                reviewed = None
        if not isinstance(reviewed, date):
            self.error(f"{path.relative_to(self.root)} requires last_verified: YYYY-MM-DD")
            return
        age = (date.today() - reviewed).days
        if age < -7:
            self.error(f"{path.relative_to(self.root)} resource review date is in the future")
        elif age > 365:
            self.warning(f"{path.relative_to(self.root)} resource review date is stale ({age} days)")

    def validate_skill_parity(self, russian: Path, english: Path) -> None:
        if not russian.is_dir() or not english.is_dir():
            return
        russian_files = {
            path.relative_to(russian).as_posix()
            for path in russian.rglob("*")
            if path.is_file() and path.name != ".DS_Store"
        }
        english_files = {
            path.relative_to(english).as_posix()
            for path in english.rglob("*")
            if path.is_file() and path.name != ".DS_Store"
        }
        if russian_files != english_files:
            missing_english = sorted(russian_files - english_files)
            missing_russian = sorted(english_files - russian_files)
            if missing_english:
                self.error(f"English skill is missing parity files: {', '.join(missing_english)}")
            if missing_russian:
                self.error(f"Russian skill is missing parity files: {', '.join(missing_russian)}")

    def validate_evals(self) -> None:
        case_sets: dict[str, set[str]] = {}
        for language in ("ru", "en"):
            path = self.root / "evals" / f"cases.{language}.yaml"
            data = self.load_yaml(path) if path.is_file() else None
            if data is None:
                self.error(f"Missing eval file: evals/cases.{language}.yaml")
                continue
            cases = data.get("cases") if isinstance(data, dict) else None
            if not isinstance(cases, list) or not cases:
                self.error(f"evals/cases.{language}.yaml must contain non-empty cases")
                continue
            identifiers: list[str] = []
            for index, case in enumerate(cases):
                if not isinstance(case, dict):
                    self.error(f"evals/cases.{language}.yaml case {index} must be a mapping")
                    continue
                identifier = case.get("id")
                if not isinstance(identifier, str):
                    self.error(f"evals/cases.{language}.yaml case {index} missing id")
                    continue
                identifiers.append(identifier)
                if not isinstance(case.get("prompt"), str) or not isinstance(case.get("expect"), list):
                    self.error(f"eval case {identifier} requires prompt and expect")
            if len(identifiers) != len(set(identifiers)):
                self.error(f"evals/cases.{language}.yaml contains duplicate ids")
            case_sets[language] = set(identifiers)

        if case_sets.get("ru") != case_sets.get("en"):
            self.error("Russian and English eval suites must contain the same ids")

    def validate_workflows(self) -> None:
        workflow_directory = self.root / ".github" / "workflows"
        for path in sorted(workflow_directory.glob("*.yml")):
            workflow = self.load_yaml(path)
            jobs = workflow.get("jobs") if isinstance(workflow, dict) else None
            if not isinstance(jobs, dict):
                self.error(f"{path.relative_to(self.root)} must contain jobs")
                continue
            for job_name, job in jobs.items():
                steps = job.get("steps") if isinstance(job, dict) else None
                if not isinstance(steps, list):
                    continue
                for index, step in enumerate(steps):
                    if not isinstance(step, dict):
                        continue
                    uses = step.get("uses")
                    options = step.get("with")
                    if not isinstance(uses, str) or not uses.startswith("actions/setup-python@"):
                        continue
                    if not isinstance(options, dict) or options.get("cache") != "pip":
                        continue
                    dependency_path = options.get("cache-dependency-path")
                    if not isinstance(dependency_path, str) or not dependency_path.strip():
                        self.error(
                            f"{path.relative_to(self.root)} job {job_name} step {index}: "
                            "pip cache requires cache-dependency-path"
                        )
                        continue
                    for relative_path in dependency_path.splitlines():
                        relative_path = relative_path.strip()
                        if relative_path and not (self.root / relative_path).is_file():
                            self.error(
                                f"{path.relative_to(self.root)} cache dependency does not exist: {relative_path}"
                            )

    def validate_markdown(self) -> None:
        for path in sorted(self.root.rglob("*.md")):
            if self.is_ignored(path):
                continue
            text = path.read_text(encoding="utf-8")
            self.validate_fences(path, text)
            for match in MARKDOWN_LINK.finditer(text):
                target = match.group(1).strip().split(maxsplit=1)[0].strip("<>")
                if not target or target.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                target_path = (path.parent / target.split("#", 1)[0]).resolve()
                if not target_path.exists():
                    self.error(f"Broken relative link in {path.relative_to(self.root)}: {target}")

    def validate_fences(self, path: Path, text: str) -> None:
        active: tuple[str, int] | None = None
        for line_number, line in enumerate(text.splitlines(), start=1):
            match = re.match(r"^\s*(`{3,}|~{3,})(.*)$", line)
            if not match:
                continue
            marker = match.group(1)
            trailing = match.group(2)
            if active is None:
                active = (marker[0], len(marker))
            elif marker[0] == active[0] and len(marker) >= active[1] and not trailing.strip():
                active = None
        if active is not None:
            self.error(f"Unclosed Markdown fence in {path.relative_to(self.root)}")

    def validate_repository_hygiene(self) -> None:
        for path in self.root.rglob("*"):
            if path.name == ".DS_Store":
                self.error(f"Unexpected .DS_Store: {path.relative_to(self.root)}")
        version_history = re.compile(r"(?<![A-Za-z0-9])v[23](?![A-Za-z0-9])", re.IGNORECASE)
        for path in self.root.rglob("*.md"):
            if self.is_ignored(path):
                continue
            if version_history.search(path.read_text(encoding="utf-8")):
                self.error(f"Internal pre-release version label found in {path.relative_to(self.root)}")

    def is_ignored(self, path: Path) -> bool:
        ignored_parts = {".git", ".venv", "dist", "__pycache__"}
        return any(part in ignored_parts for part in path.relative_to(self.root).parts)


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate the dotnet-mentor repository")
    parser.add_argument("root", nargs="?", default=Path(__file__).resolve().parents[1])
    parser.add_argument("--strict", action="store_true", help="Treat warnings as failures")
    return parser.parse_args()


def main() -> int:
    arguments = parse_arguments()
    validator = Validator(Path(arguments.root), arguments.strict)
    return 0 if validator.validate() else 1


if __name__ == "__main__":
    sys.exit(main())
