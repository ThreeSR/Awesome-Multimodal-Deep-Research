#!/usr/bin/env python3
"""Reorder the paper entries in README.md by arXiv id, most-recent first.

Each entry starts with a line beginning with `🔹 ` and runs until the next
entry or the next heading. Within every `###` section the entries are sorted by
their arXiv id (YYMM.NNNNN), newest first; entries without an arXiv id (repos,
product pages) go to the bottom of their section in their current order.
Fenced code blocks (e.g. the example in How to Contribute) are left alone.

Usage: python3 scripts/claude_code/sort_entries_by_date.py [README.md]
"""
import re
import sys

PATH = sys.argv[1] if len(sys.argv) > 1 else "README.md"

with open(PATH, encoding="utf-8") as f:
    lines = f.read().split("\n")

fence_re = re.compile(r"^\s*`{3,}")
head_re = re.compile(r"^#{1,6}\s")
id_re = re.compile(r"arxiv\.org/abs/(\d{4})\.(\d{4,5})")

in_fence = False
fenced = []
for ln in lines:
    if fence_re.match(ln):
        fenced.append(True)
        in_fence = not in_fence
    else:
        fenced.append(in_fence)


def is_entry(i):
    return not fenced[i] and lines[i].startswith("🔹 ")


def is_heading(i):
    return not fenced[i] and bool(head_re.match(lines[i]))


def id_key(block):
    m = id_re.search(block[0])
    return (int(m.group(1)), int(m.group(2))) if m else (0, 0)


out = []
i, n = 0, len(lines)
while i < n:
    if is_entry(i):
        entries = []
        while i < n and is_entry(i):
            j = i + 1
            while j < n and not is_entry(j) and not is_heading(j):
                j += 1
            entries.append(lines[i:j])
            i = j
        # stable sort: equal keys (no arXiv id) keep their order
        for block in sorted(entries, key=id_key, reverse=True):
            while block and block[-1].strip() == "":
                block.pop()
            out.extend(block)
            out.append("")
    else:
        out.append(lines[i])
        i += 1

text = re.sub(r"\n{3,}", "\n\n", "\n".join(out))
if not text.endswith("\n"):
    text += "\n"
with open(PATH, "w", encoding="utf-8") as f:
    f.write(text)
print(f"sorted {PATH}")
