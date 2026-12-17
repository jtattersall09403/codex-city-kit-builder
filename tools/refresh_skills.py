"""Rebuild both complete packages from the checkout without a city render."""
from pathlib import Path
import subprocess
import sys

if __name__ == "__main__":
    authoring = Path(__file__).resolve().parents[1] / "skills/authoring"
    for name in ("recipes", "verify_recipes"):
        subprocess.run([sys.executable, authoring / (name + ".py")], check=True)
