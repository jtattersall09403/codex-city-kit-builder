"""Rebuild each door cut, then compare at hand range and the atlas switch."""
import argparse
from functools import partial
from pathlib import Path
from unittest.mock import patch

import house
import master_trial as master
import streets
import switch_trial as switch

DOOR='Leaf'
ENTRY='TmImperialEntry'
CLOSE=[
    (DOOR,[.61,-3.36,1.6],[0,0,1.14],36),
    (DOOR,[.434,-.68,1.182],[.072,-.094,1.062],50),
    (DOOR,[-.704,-.797,1.47],[-.39,-.04,1.80],39),
    (ENTRY,[.94,-1.92,1.56],[0,-.094,2.612],39),
    (ENTRY,[-.53,-.88,3.16],[0,-.09,2.588],36),
]
DISTANT=[
    ('Approach',DOOR,[.17,-1],[0,0,1.14],1.65),
    ('Rings',DOOR,[1,-.48],[0,-.12,1.05],1.65),
    ('Boards',DOOR,[-.3,-1],[0,0,1.14],16),
    ('Overdoor',ENTRY,[.2,-1],[0,-.08,2.62],1.65),
    ('Crown',ENTRY,[-.7,-1],[0,-.08,2.62],18),
]


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('out',type=Path)
    cli.add_argument('--control',action='store_true')
    args=cli.parse_args()
    stock={DOOR:streets.leaf if args.control else partial(streets.leaf,detailed=True),
           ENTRY:partial(house._bay,family='imperial',door=True)}
    with patch.object(master,'CAMERAS',CLOSE),patch.object(master,'recipes',lambda:stock):
        master.run(args.out/'close')
    with patch.object(switch,'CASES',DISTANT),patch.dict(switch.TARGETS,
            {DOOR:{'iron','oak','bronze','endgrain'}, ENTRY:{'quarry','iron','freestone'}}):
        switch.run(args.out/'distance')
