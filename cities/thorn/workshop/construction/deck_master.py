"""Compare the crossing in the same frame across source, near and distant cuts."""
import argparse
from pathlib import Path
from unittest.mock import patch
import grainwall
import master_trial as trial

VIEWS=[
    ('Causeway',[5.5,-6.3,4.5],[0.,0.,-.2],34),
    ('Causeway',[-.86,-2.58,.36],[-.9,.46,0.],28),
    ('Causeway',[1.95,-1.61,.81],[2.62,-.8,-.02],43),
    ('Causeway',[3.98,-3.24,-.34],[2.95,-.83,-.12],32),
]


def crossing():
    lib={}
    grainwall.crossing(lib,lambda *args:None,0,8,0)
    return lib


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    with patch.object(trial,'CAMERAS',VIEWS),patch.object(trial,'recipes',crossing):
        trial.run(args.output)
