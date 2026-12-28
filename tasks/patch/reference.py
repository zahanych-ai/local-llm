import io
import re
from dataclasses import dataclass, field

HEADER = re.compile(r"@@ -(\d+)(?:,(\d+))? \+\d+(?:,(\d+))? @@")


@dataclass
class Hunk:
    start: int
    old: list[str] = field(default_factory=list)
    new: list[str] = field(default_factory=list)


def apply_patch(text, patch):
    source = list(io.StringIO(text))  # splits on \n only, and keeps it
    result, done, offset = [], 0, 0
    for hunk in parse(patch):
        first_line = hunk.start - 1 if hunk.old else hunk.start
        expected = first_line + offset
        found = find_nearest(source, hunk.old, done, expected)
        result += source[done:found] + hunk.new
        done = found + len(hunk.old)
        offset = found - first_line
    return "".join(result + source[done:])


def parse(patch):
    hunks = []
    old_left = new_left = 0
    last_changed = []  # the sides that hold the previous line
    for line in patch.split("\n"):
        in_hunk = old_left > 0 or new_left > 0
        header = HEADER.match(line)
        if header and not in_hunk:
            start, old_count, new_count = header.groups(default="1")
            old_left, new_left = int(old_count), int(new_count)
            hunks.append(Hunk(int(start)))
        elif line.startswith("\\"):
            for side in last_changed:
                side[-1] = side[-1].removesuffix("\n")
        elif in_hunk:
            hunk, kind, content = hunks[-1], line[:1] or " ", line[1:] + "\n"
            if kind not in " -+":
                raise ValueError(f"unexpected line in a hunk: {line!r}")
            last_changed = []
            if kind in " -":
                last_changed.append(hunk.old)
                old_left -= 1
            if kind in " +":
                last_changed.append(hunk.new)
                new_left -= 1
            for side in last_changed:
                side.append(content)
    return hunks


def find_nearest(source, old, start, expected):
    positions = range(start, len(source) - len(old) + 1)
    matches = [position for position in positions if source[position : position + len(old)] == old]
    if not matches:
        raise ValueError("a hunk does not match the text")
    return min(matches, key=lambda position: (abs(position - expected), position))
