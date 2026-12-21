"""Run the master trial on both sizes of Imperial roof, low and high."""
import argparse
from pathlib import Path
from unittest.mock import patch

import house
import master_trial as trial

VIEWS = [
    ('TmHip32',[8.5,-11.,7.5],[0,0,1.12],29),
    ('TmHip32',[1.9,-6.2,-1.74],[.5,-3.7,.12],34),
    ('TmHip53',[10.,-17.,11.],[0,0,1.57],29),
    ('TmHip53',[9.9,-7.6,-.43],[8.,-4.7,.06],28),
]


def imperial():
    stock={}
    for w,d in ((3,2),(5,3)):
        house.assemble(stock,lambda *args:None,'imperial',w,d,1)
    return stock


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    with patch.object(trial,'CAMERAS',VIEWS), patch.object(trial,'recipes',imperial):
        trial.run(args.output)
