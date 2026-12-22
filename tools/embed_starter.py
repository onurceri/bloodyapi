"""Copies examples/starter into cli/starter.blood, the text `bloody new` writes.

With --check, changes nothing and fails when the copy is out of date.
"""
import pathlib
import sys

root = pathlib.Path(__file__).resolve().parent.parent
files = ["main.blood", "notes.blood", "notes_tests.blood", "AGENTS.md"]
out = [
    "/// Generated from `examples/starter` by `tools/embed_starter.py`. Do not edit.",
    "namespace bloody.cli",
    "",
    "/// Each file's name and text. `starter` stands for the project's name.",
    "priv fn starter_files() -> Vec<(str, str)> {",
    "    [",
]
for name in files:
    text = (root / "examples/starter" / name).read_text()
    if '"##' in text:
        sys.exit(f"{name} contains a raw string end")
    out.append(f'        ("{name}", r##"{text}"##),')
out += ["    ]", "}", ""]
made = "\n".join(out)
target = root / "cli/starter.blood"
if "--check" in sys.argv:
    if not target.exists() or target.read_text() != made:
        sys.exit("cli/starter.blood is out of date: run python3 tools/embed_starter.py")
else:
    target.write_text(made)
