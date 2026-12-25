"""Run from workshop with the prepared site src on PYTHONPATH and KIT_PROFILE=game."""
import argparse
from pathlib import Path
import os

p=argparse.ArgumentParser()
p.add_argument('previous', type=Path)
p.add_argument('destination', type=Path)
p.add_argument('writer', type=Path)
p.add_argument('--previous-export-only', action='store_true')
a=p.parse_args()
assert os.environ['KIT_PROFILE']=='game'

import shelf_trial, shelf_export, roomkit, dres_ledger_shelf

if a.previous_export_only:
    shelf_export.run(a.previous/'revised',a.previous/'native',a.writer)
else:
    dest=a.destination
    dest.mkdir(parents=True,exist_ok=False)
    shelf_trial.ROOMS=a.previous/'base'
    shelf_trial.run(dest/'revised')
    for key in ('DresLedgerShelf','DresLedgerShelfNarrow'):
        roomkit.bake(dest/key,dres_ledger_shelf.makers(),[[key,0,0,0,0,'trial',1,1,1]],
                     roomkit.read(Path('kits/materials/scales.json')))
    shelf_export.run(dest/'revised',dest/'native',a.writer)
