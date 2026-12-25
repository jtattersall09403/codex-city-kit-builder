"""Independent, unbound alternate placement for the Canal25 household counter."""
from pathlib import Path
import math, sys
import fit_recessed as trial
import roomcheck

def build(baseline, output, scales):
    output.mkdir(exist_ok=False,parents=True)
    job=trial.trial(output,baseline,trial.read(scales),'Canal25',trial.stock.LEDGER,
                    [2.88,-1.6,0,-math.pi/2],None)
    trial.write(output/'index.json',{'Canal25':job})
    print(job['revision'],flush=True)

if __name__=='__main__':
    build(*map(Path,sys.argv[1:]))
