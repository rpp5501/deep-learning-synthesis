"""Run the trusted, plain-Python companion notebook without a notebook server."""
import json
import sys
from pathlib import Path

LABS = Path(__file__).resolve().parents[1] / "notebooks"


def run(name="01-attention.ipynb"):
    path = LABS / name
    scope = {"__name__": "__main__"}
    notebook = json.loads(path.read_text(encoding="utf-8"))
    for i, cell in enumerate(notebook["cells"], 1):
        if cell["cell_type"] == "code":
            program = compile("".join(cell["source"]), f"{path.name} cell {i}", "exec")
            exec(program, scope)
    return scope


if __name__ == "__main__":
    sys.path.insert(0, str(LABS.parent))
    for notebook in sorted(LABS.glob("[0-9]*.ipynb")):
        print(notebook.name)
        run(notebook.name)
