from pathlib import Path
import os,sys
import dres_ledger_shelf,shelf_trial,shelf_export
root=Path(sys.argv[1]).resolve()
shelf_trial.ROOMS=Path(sys.argv[2]).resolve()
print('generator',dres_ledger_shelf.__file__,flush=True)
shelf_trial.run(root/'revised')
shelf_export.run(root/'revised',root/'native',Path(os.environ['NIF_WRITER']))
