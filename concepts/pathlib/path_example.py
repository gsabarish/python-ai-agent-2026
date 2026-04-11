"""
path_example.py
---------------
pathlib.Path replaces string-based file paths with an object that understands
how paths work — separators, parent directories, extensions, and more.
No more os.path.join() or fragile string concatenation.
"""

from pathlib import Path

# ------------------------------------------------------------
# 1. CREATING A PATH
# ------------------------------------------------------------

# From a string
p = Path("/Users/sgopal/project/runbooks/high-cpu.md")

# From the current file's location — __file__ is the path to the running script
# This is the most common pattern in projects
here = Path(__file__).parent          # folder containing this script
print(f"This script lives in: {here}")

# ------------------------------------------------------------
# 2. BUILDING PATHS WITH /
# ------------------------------------------------------------

# Use / to join path parts — works on Mac, Linux, and Windows
runbooks_dir = here / "runbooks"
specific_file = here / "runbooks" / "high-cpu.md"

print(f"Runbooks dir: {runbooks_dir}")
print(f"Specific file: {specific_file}")

# Compare to the old way — harder to read, OS-specific
import os
old_way = os.path.join(os.path.dirname(__file__), "runbooks", "high-cpu.md")
print(f"Old way:       {old_way}")

# ------------------------------------------------------------
# 3. USEFUL PATH PROPERTIES
# ------------------------------------------------------------

p = Path("/Users/sgopal/project/runbooks/high-cpu.md")

print(f"Name:      {p.name}")       # high-cpu.md
print(f"Stem:      {p.stem}")       # high-cpu  (name without extension)
print(f"Suffix:    {p.suffix}")     # .md
print(f"Parent:    {p.parent}")     # /Users/sgopal/project/runbooks

# ------------------------------------------------------------
# 4. CHECKING IF A PATH EXISTS
# ------------------------------------------------------------

p = Path(__file__).parent
print(f"Does this folder exist? {p.exists()}")       # True
print(f"Is it a directory?      {p.is_dir()}")       # True
print(f"Is it a file?           {p.is_file()}")      # False

# ------------------------------------------------------------
# 5. FINDING FILES BY PATTERN — glob()
# ------------------------------------------------------------

# Find all .py files in the same folder as this script
py_files = list(Path(__file__).parent.glob("*.py"))
print(f"\n.py files in this folder: {py_files}")

# Find all .md files recursively across all subfolders
# md_files = list(Path(__file__).parent.glob("**/*.md"))

# ------------------------------------------------------------
# 6. READING A FILE — how we'll use it in assistant.py
# ------------------------------------------------------------

# Path.read_text() reads the entire file as a string — no need to open/close
# runbook_text = Path("runbooks/high-cpu.md").read_text()

# The pattern we'll use in assistant.py:
# for path in RUNBOOKS_DIR.glob("*.md"):
#     content = path.read_text()
#     # add to system prompt
