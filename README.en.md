> My personal .NET learning skill, built around my goals, preferences, and preferred way of studying.

🌐 [Русская версия](README.md)

# .NET Mentor

`.NET Mentor` is a text-first adaptive mentor for learning C# and .NET from the first console program to independent backend development, testing, debugging, and portfolio work.

The Russian edition is primary. This English edition is complete but secondary and installs under the separate skill name `dotnet-mentor-en`.

## Core learning loop

```text
one precise theory source
→ plain-language explanation
→ recall or prediction
→ independent practice
→ real execution and verification
→ error analysis
→ evidence and spaced review
→ one next physical action
```

The system preserves learner authorship. The mentor selects sources and tasks, explains, gives graduated hints, and reviews, but does not normally write the learner's substantive note or core solution.

## Key features

- staged C# and .NET backend roadmap;
- text-first theory from official sources;
- independent tasks with normal, boundary, and invalid cases;
- hint ladder and honest assistance tracking;
- cold checks, transfer tasks, debugging labs, code reading, work tickets, and stage challenges;
- real `dotnet build`, `dotnet test`, and `dotnet run` verification;
- separate course progress and mastery levels 0–5;
- Obsidian for understanding and GitHub for code and evidence;
- safe `read-only`, `local-progress`, and `repo-workflow` write modes;
- validation, tests, reproducible packages, Git hooks, and GitHub Actions.

## Install

Russian primary edition:

```bash
mkdir -p "${CODEX_HOME:-$HOME/.codex}/skills/dotnet-mentor"
rsync -a --delete skills/dotnet-mentor/ "${CODEX_HOME:-$HOME/.codex}/skills/dotnet-mentor/"
```

English secondary edition:

```bash
mkdir -p "${CODEX_HOME:-$HOME/.codex}/skills/dotnet-mentor-en"
rsync -a --delete skills/dotnet-mentor-en/ "${CODEX_HOME:-$HOME/.codex}/skills/dotnet-mentor-en/"
```

## Example prompts

```text
Use $dotnet-mentor-en. I am starting C# from zero.
Explain List<T> in plain language and give me a task without the solution.
Review my code but do not fix it for me.
Run a cold check on LINQ.
Give me a realistic Todo API work ticket.
Run a stage challenge using only topics I have already learned.
```

## Development checks

```bash
python3 -m pip install -r requirements-dev.txt
python3 -m unittest discover -s tests -v
python3 scripts/validate_skill.py . --strict
python3 scripts/build_release.py
```

CI validates the structure of `evals/` but does not execute a model. Behavioral forward tests follow the manual protocol in [evals/README.md](evals/README.md).

See the primary [Russian README](README.md) for the full repository description, release workflow, hooks, and safety model.

## License

MIT. See [LICENSE](LICENSE).
