#!/usr/bin/env python3
"""Report the build status of the learning library and create placeholder READMEs.

The planned content of every week and project lives in ``curriculum.toml``.
This script compares that plan with the files on disk.

Usage (from any folder; only the standard library is needed, Python 3.11+)::

    python3 curriculum.py status            # one line per week / project / section
    python3 curriculum.py status --missing  # also list every missing file
    python3 curriculum.py stubs             # create placeholder READMEs (never overwrites)

A README that still contains the PLACEHOLDER_MARKER is counted as "planned",
not as written content.
"""

from __future__ import annotations

import argparse
import sys
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

HERE = Path(__file__).resolve().parent
PLACEHOLDER_MARKER = "<!-- STATUS: PLACEHOLDER -->"


@dataclass
class Unit:
    """A week, project or shared section with its list of expected files."""

    label: str
    folder: Path
    expected: list[Path] = field(default_factory=list)

    def existing(self) -> list[Path]:
        return [p for p in self.expected if p.exists() and not is_placeholder(p)]

    def missing(self) -> list[Path]:
        return [p for p in self.expected if not p.exists() or is_placeholder(p)]


def is_placeholder(path: Path) -> bool:
    return path.suffix == ".md" and PLACEHOLDER_MARKER in path.read_text(encoding="utf-8")


def load_manifest() -> tuple[dict, Path]:
    manifest = tomllib.loads((HERE / "curriculum.toml").read_text(encoding="utf-8"))
    root = (HERE / manifest["program_root"]).resolve()
    return manifest, root


def solution_files(week: dict) -> list[str]:
    """Derive the expected solution files of a week from its learning files."""
    files = set(week["files"])
    expected = []
    if "exercises.md" in files:
        expected.append("exercise-solutions.md")
    if week["lessons"]:
        expected.append("knowledge-check-answers.md")
    if "assessment.md" in files:
        expected.append("assessment-answers.md")
    if "mini-project.md" in files:
        expected.append("mini-project-solution.md")
    return expected


def build_units(manifest: dict, root: Path) -> list[Unit]:
    units: list[Unit] = []
    for week in manifest["weeks"]:
        folder = root / week["folder"]
        expected = [folder / name for name in week["files"]]
        expected += [folder / "lessons" / name for name, _ in week["lessons"]]
        solutions = root / "07-EXERCISE-SOLUTIONS" / f"WEEK-{week['number']:02d}"
        expected += [solutions / name for name in solution_files(week)]
        units.append(Unit(f"Week {week['number']:>2} - {week['title']}", folder, expected))
    for project in manifest["projects"]:
        folder = root / project["folder"]
        expected = [folder / name for name in project["files"]]
        expected += [folder / "milestones" / name for name, _ in project["milestones"]]
        units.append(Unit(f"{project['id']} - {project['title']}", folder, expected))
    for section in manifest["sections"]:
        folder = root / section["folder"]
        units.append(Unit(section["folder"], folder, [folder / name for name in section["files"]]))
    return units


def command_status(show_missing: bool) -> int:
    manifest, root = load_manifest()
    units = build_units(manifest, root)
    total_expected = total_existing = 0
    print(f"{'Unit':<70} {'Done':>9}  State")
    print("-" * 92)
    for unit in units:
        done, expected = len(unit.existing()), len(unit.expected)
        total_existing += done
        total_expected += expected
        state = "COMPLETE" if done == expected else ("in progress" if done else "planned")
        print(f"{unit.label[:70]:<70} {done:>4}/{expected:<4}  {state}")
        if show_missing and done < expected:
            for path in unit.missing():
                print(f"      missing: {path.relative_to(root)}")
    print("-" * 92)
    percent = 100 * total_existing / total_expected if total_expected else 0
    print(f"Planned library files written: {total_existing}/{total_expected} ({percent:.0f}%)")
    return 0


def week_placeholder(week: dict, manifest: dict) -> str:
    phase = next(p for p in manifest["phases"] if p["number"] == week["phase"])
    lessons = "\n".join(
        f"{i}. Lesson {week['number']}.{i} - {title}" for i, (_, title) in enumerate(week["lessons"], 1)
    ) or "This week is dedicated to the major project. See the project folder."
    chapters = ", ".join(str(c) for c in week["chapters"])
    extras = []
    if week.get("mini_project"):
        extras.append(f"- Mini-project: {week['mini_project']}")
    if week.get("assignment"):
        extras.append(f"- Assignment: {week['assignment']}")
    extra_text = "\n".join(extras) or "- See the project folder."
    return f"""{PLACEHOLDER_MARKER}

# Week {week['number']} - {week['title']}

> **Status: planned.** This week's full content has not been written yet. It is
> scheduled for content batch {phase['batch']} (Phase {phase['number']}). The plan
> below is final, so you can already see what the week will contain.

**Phase {phase['number']}:** {phase['title']}

**Ebook chapters:** {chapters}

## Planned lessons

{lessons}

## Planned practical work

{extra_text}

See [STUDY-PLAN.md](../../STUDY-PLAN.md) for the day-by-day plan of this week.
"""


def project_placeholder(project: dict) -> str:
    milestones = "\n".join(f"- **{name.split('-')[0]}** - {title}" for name, title in project["milestones"])
    weeks = ", ".join(str(w) for w in project["weeks"])
    return f"""{PLACEHOLDER_MARKER}

# {project['title']}

> **Status: planned.** The complete implementation guide is scheduled for
> content batch {project['batch']}. The milestone plan below is final.

**Built during weeks:** {weeks}

## Planned milestones

{milestones}

See [ROADMAP.md](../../ROADMAP.md) for how this project fits into the program.
"""


def command_stubs() -> int:
    manifest, root = load_manifest()
    created = 0
    targets = [(root / w["folder"] / "README.md", week_placeholder(w, manifest)) for w in manifest["weeks"]]
    targets += [(root / p["folder"] / "README.md", project_placeholder(p)) for p in manifest["projects"]]
    for path, content in targets:
        if path.exists():
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        created += 1
        print(f"created placeholder: {path.relative_to(root)}")
    print(f"{created} placeholder README(s) created.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    status = sub.add_parser("status", help="show what is written and what is missing")
    status.add_argument("--missing", action="store_true", help="list every missing file")
    sub.add_parser("stubs", help="create placeholder READMEs for unwritten weeks and projects")
    args = parser.parse_args()
    if args.command == "status":
        return command_status(args.missing)
    return command_stubs()


if __name__ == "__main__":
    sys.exit(main())
