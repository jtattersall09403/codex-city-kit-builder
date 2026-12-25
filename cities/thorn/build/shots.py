"""Record a round: python shots.py FILE TITLE NOTE (copies nothing; the image is already in the gallery)."""
import json, sys, datetime
from pathlib import Path
G = Path(__file__).resolve().parents[1]/'progress/gallery'
f, t, n = sys.argv[1:4]; assert (G/f).exists(), f
with open(G/'captions.jsonl', 'a') as o: o.write(json.dumps(dict(file=f, at=datetime.datetime.now(datetime.UTC).strftime('%Y-%m-%dT%H:%MZ'), title=t, note=n))+'\n')
