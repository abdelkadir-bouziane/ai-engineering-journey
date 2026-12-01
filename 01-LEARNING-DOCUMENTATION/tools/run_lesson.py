#!/usr/bin/env python3
"""Execute the code of a lesson and keep its "Expected output" blocks truthful.

A lesson's runnable code is every ```python block inside a section whose
heading starts with "## Step". Blocks are executed in order, in one shared
namespace (like a notebook), with the lesson's code folder as the working
directory. Mark a block ```python skip to exclude it.

When a python block is followed by a line starting with "**Expected output**"
and a ```text block, that text block is replaced with the real output of the
python block (with --write). The concatenated runnable code is also written to
<code-dir>/<script-name>.py, so the learner can run the whole lesson at once.

Usage (run it with the Python environment of the week, e.g. `uv run`)::

    python run_lesson.py LESSON.md --code-dir ../code --script lesson_05_numpy.py --write
    python run_lesson.py LESSON.md --code-dir ../code            # check only, no changes

Exit status 1 if a block raises an exception or (without --write) if an
expected output differs from the real output.
"""

from __future__ import annotations

import argparse
import contextlib
import io
import os
import re
import sys
import traceback
from dataclasses import dataclass
from pathlib import Path

FENCE_OPEN = re.compile(r"^```(\w+)?(.*)$")


@dataclass
class Block:
    language: str
    options: str
    start: int  # index of the opening fence line
    end: int  # index of the closing fence line
    section: str

    def code(self, lines: list[str]) -> str:
        return "\n".join(lines[self.start + 1 : self.end])


def parse_blocks(lines: list[str]) -> list[Block]:
    blocks: list[Block] = []
    section = ""
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("## "):
            section = line[3:].strip()
        match = FENCE_OPEN.match(line)
        if match and line.startswith("```"):
            j = i + 1
            while j < len(lines) and not lines[j].startswith("```"):
                j += 1
            blocks.append(Block(match.group(1) or "", match.group(2).strip(), i, j, section))
            i = j + 1
            continue
        i += 1
    return blocks


def expected_output_block(lines: list[str], blocks: list[Block], index: int) -> Block | None:
    """Return the text block that documents the output of blocks[index], if any."""
    current = blocks[index]
    if index + 1 >= len(blocks):
        return None
    following = blocks[index + 1]
    if following.language != "text":
        return None
    between = [line.strip() for line in lines[current.end + 1 : following.start] if line.strip()]
    if between and between[0].startswith("**Expected output**"):
        return following
    return None


def run(lesson: Path, code_dir: Path, script: str | None, write: bool) -> int:
    lines = lesson.read_text(encoding="utf-8").splitlines()
    blocks = parse_blocks(lines)
    runnable = [
        (k, b)
        for k, b in enumerate(blocks)
        if b.language == "python" and b.section.startswith("Step") and "skip" not in b.options
    ]
    if not runnable:
        print(f"{lesson.name}: no runnable blocks.")
        return 0

    namespace: dict[str, object] = {"__name__": "__main__"}
    replacements: dict[int, list[str]] = {}
    mismatches = 0
    previous_cwd = Path.cwd()
    os.chdir(code_dir)
    sys.path.insert(0, str(code_dir))
    try:
        for k, block in runnable:
            buffer = io.StringIO()
            try:
                with contextlib.redirect_stdout(buffer):
                    # dont_inherit: lesson code must not inherit this file's __future__ imports,
                    # so it behaves exactly like a standalone script.
                    code = compile(block.code(lines), f"{lesson.name}:block{k}", "exec", dont_inherit=True)
                    exec(code, namespace)
            except Exception:  # noqa: BLE001 - report any failure of lesson code
                print(f"ERROR in {lesson.name}, block starting at line {block.start + 1}:")
                traceback.print_exc()
                return 1
            output = [line.rstrip() for line in buffer.getvalue().rstrip().splitlines()]
            target = expected_output_block(lines, blocks, k)
            if target is None:
                continue
            documented = [line.rstrip() for line in lines[target.start + 1 : target.end]]
            if documented != output:
                mismatches += 1
                replacements[target.start] = output
                print(f"{lesson.name}: output of block at line {block.start + 1} {'updated' if write else 'differs'}")
    finally:
        os.chdir(previous_cwd)
        sys.path.remove(str(code_dir))

    if script:
        header = (
            f'"""Runnable code of {lesson.name}.\n\n'
            "Generated from the lesson by tools/run_lesson.py. Run it from this folder:\n\n"
            f"    uv run python {script}\n"
            '"""\n'
        )
        body = "\n\n".join(b.code(lines) for _, b in runnable)
        (code_dir / script).write_text(header + "\n" + body + "\n", encoding="utf-8")

    if write and replacements:
        new_lines: list[str] = []
        skip_until = -1
        for idx, line in enumerate(lines):
            if idx <= skip_until:
                continue
            if idx in replacements:
                closing = next(b.end for b in blocks if b.start == idx)
                new_lines.append(line)
                new_lines.extend(replacements[idx])
                new_lines.append(lines[closing])
                skip_until = closing
                continue
            new_lines.append(line)
        lesson.write_text("\n".join(new_lines) + "\n", encoding="utf-8")

    print(f"{lesson.name}: {len(runnable)} block(s) executed, {mismatches} output block(s) {'updated' if write else 'different'}.")
    return 1 if (mismatches and not write) else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("lesson", type=Path)
    parser.add_argument("--code-dir", type=Path, required=True, help="working directory for the code")
    parser.add_argument("--script", help="file name for the concatenated runnable code")
    parser.add_argument("--write", action="store_true", help="update expected outputs in the lesson")
    args = parser.parse_args()
    return run(args.lesson.resolve(), args.code_dir.resolve(), args.script, args.write)


if __name__ == "__main__":
    sys.exit(main())
