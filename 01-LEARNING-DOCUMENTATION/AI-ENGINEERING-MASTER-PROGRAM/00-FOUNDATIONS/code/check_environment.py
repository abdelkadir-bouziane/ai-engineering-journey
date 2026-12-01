#!/usr/bin/env python3
"""Check that the tools needed by the AI Engineering Master Program are installed.

Run it with any Python 3.10+ interpreter:

    python3 check_environment.py

It never installs anything. It prints what it finds and what is missing,
and exits with status 1 if a required tool is missing.
"""

from __future__ import annotations

import platform
import shutil
import subprocess
import sys
from dataclasses import dataclass


@dataclass(frozen=True)
class Tool:
    name: str
    command: list[str]
    needed_from_week: int
    required: bool = True


TOOLS: list[Tool] = [
    Tool("git", ["git", "--version"], 1),
    Tool("uv", ["uv", "--version"], 1),
    Tool("node", ["node", "--version"], 5),
    Tool("npm", ["npm", "--version"], 5),
    Tool("docker", ["docker", "--version"], 6),
    Tool("docker compose", ["docker", "compose", "version"], 6),
    Tool("ollama", ["ollama", "--version"], 4, required=False),
    Tool("nvidia-smi (NVIDIA GPU)", ["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"], 3, required=False),
    Tool("kubectl", ["kubectl", "version", "--client"], 19, required=False),
    Tool("kind", ["kind", "--version"], 19, required=False),
    Tool("aws", ["aws", "--version"], 18, required=False),
]


def run(command: list[str]) -> str | None:
    """Return the first line of the command output, or None if it cannot run."""
    if shutil.which(command[0]) is None:
        return None
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=15, check=False)
    except (OSError, subprocess.TimeoutExpired):
        return None
    output = (result.stdout or result.stderr).strip()
    return output.splitlines()[0] if result.returncode == 0 and output else None


def main() -> int:
    print(f"System : {platform.system()} {platform.release()} ({platform.machine()})")
    print(f"Python : {sys.version.split()[0]} at {sys.executable}\n")

    missing_required = []
    for tool in TOOLS:
        version = run(tool.command)
        if version:
            status = "OK      "
        elif tool.required:
            status = "MISSING "
            missing_required.append(tool.name)
        else:
            status = "optional"
        detail = version or f"not found (needed from week {tool.needed_from_week})"
        print(f"[{status}] {tool.name:<26} {detail}")

    print()
    if missing_required:
        print("Install the missing tools before the week that needs them:", ", ".join(missing_required))
        return 1
    print("All required tools are installed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
