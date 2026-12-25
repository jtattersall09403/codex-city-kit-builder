"""Isolated compatibility batch for the five unchanged stock items and tally."""
from pathlib import Path
import roomkit,dres_fittings,dres_ledger_shelf,dres_tally
import sys

pool={**dres_fittings.makers(),**dres_ledger_shelf.makers(),**dres_tally.makers()}
layout=[[key,3*i,0.,0.,0.,'trial',1.,1.,1.] for i,key in enumerate(pool)]
print(roomkit.bake(Path(sys.argv[1]),pool,layout,roomkit.read(Path('kits/materials/scales.json')))[1])
