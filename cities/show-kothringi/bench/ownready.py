# ownready.py   before a reading: each scene's and room's own pictures (own.txt) cut for tools/ownlook.py in work/ownlook/kothringi/NAME; prints the OWN lines of the readers' brief
import subprocess
from pathlib import Path
R = Path(__file__).resolve().parents[3]; B = 'work/explore/show-kothringi/big'
study = {n: l.split(' | ')[1].split(' ', 1)[1] for l in (R/'cities/show-kothringi/bench/close.txt').read_text().splitlines() for n in l.split('NAMES ')[1].split()}
for l in (R/'cities/show-kothringi/bench/own.txt').read_text().splitlines():
    q = l.split(' | '); scene = q[0]
    for n, k in zip(q[::2], q[1::2]):
        D = f'work/ownlook/kothringi/{n}'; P = [f'{B}/{scene}-{i}.jpg' for i in k.split()]; (R/D).mkdir(parents=True, exist_ok=True)
        subprocess.run(['python', 'tools/ownlook.py', 'cut', D, *P], cwd=R, check=True, capture_output=True); print(f'OWN {D} | STUDY {study[n]} | {" ".join(P)}')
