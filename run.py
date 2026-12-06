"""One command to get the bookstore running:  python3 run.py

1. Creates .venv and installs requirements.txt (only the first time).
2. Builds bookstore.db from db_lab.ipynb (only if it's missing).
3. Starts the website at http://127.0.0.1:8000
"""

import subprocess
import sys
import venv
from pathlib import Path

REPO = Path(__file__).parent
VENV = REPO / ".venv"
PYTHON = VENV / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")


def run(*command):
    subprocess.run([str(part) for part in command], check=True)


if not PYTHON.exists():
    print("Creating .venv ...", flush=True)
    venv.create(VENV, with_pip=True)

if subprocess.run([str(PYTHON), "-c", "import fastapi, uvicorn"], capture_output=True).returncode != 0:
    print("Installing requirements ...", flush=True)
    run(PYTHON, "-m", "pip", "install", "--quiet", "--disable-pip-version-check", "-r", REPO / "requirements.txt")

if not (REPO / "bookstore.db").exists():
    print("Building bookstore.db from db_lab.ipynb ...", flush=True)
    run(PYTHON, REPO / "app" / "build_db.py")

print("\nBookstore is running. Open http://127.0.0.1:8000  (Ctrl+C to stop)\n", flush=True)
try:
    run(PYTHON, REPO / "app" / "app.py")
except KeyboardInterrupt:
    print("\nStopped.")
