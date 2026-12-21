"""Expose the authored Thorn modules to unit tests without a prepared site."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / 'cities/thorn'
FOLDERS = json.loads((SITE / 'kit.json').read_text())['sourceFolders']
WORKSHOP = (SITE, *(SITE / name for name in FOLDERS))
