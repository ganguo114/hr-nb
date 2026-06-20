from __future__ import annotations

import subprocess
import sys
from pathlib import Path


if __name__ == "__main__":
    app = Path(__file__).parent / "src" / "main.py"
    raise SystemExit(
        subprocess.call([sys.executable, "-m", "streamlit", "run", str(app), *sys.argv[1:]])
    )
