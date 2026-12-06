"""Build bookstore.db from db_lab.ipynb, without needing Jupyter.

Runs every db.executescript(\"\"\" ... \"\"\") block in the notebook, in order:
CREATE, INSERT, UPDATE, DELETE. The notebook stays the only place the SQL lives.

Usage:  python app/build_db.py
"""

import json
import re
import sqlite3
from pathlib import Path

REPO_FOLDER = Path(__file__).parent.parent
NOTEBOOK = REPO_FOLDER / "db_lab.ipynb"
DB_PATH = REPO_FOLDER / "bookstore.db"


def notebook_code():
    """All code cells of the notebook, joined into one string."""
    cells = json.loads(NOTEBOOK.read_text())["cells"]
    return "\n".join("".join(cell["source"]) for cell in cells if cell["cell_type"] == "code")


def notebook_sql():
    """Every db.executescript(\"\"\" ... \"\"\") block in the notebook, in order."""
    return re.findall(r'db\.executescript\("""(.*?)"""\)', notebook_code(), re.DOTALL)


def build(db_path=DB_PATH):
    db_path.unlink(missing_ok=True)  # start from an empty database, like the notebook does
    db = sqlite3.connect(db_path)
    db.execute("PRAGMA foreign_keys = ON")
    for script in notebook_sql():
        db.executescript(script)
    db.close()


if __name__ == "__main__":
    build()
    print(f"Built {DB_PATH}")
