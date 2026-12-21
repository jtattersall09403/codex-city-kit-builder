"""Fort practice ground and armoury, identical cameras on three cuts and at the viewer switch."""
import argparse
from pathlib import Path
from unittest.mock import patch

import master_trial as master
import switch_trial as switch

PELL='MothPell'
ISSUE='TmMothArmsJamb'
CLOSE=[
    master.CAMERAS[-2],
    (PELL,[1.31,-1.13,1.63],[.372,-.191,1.314],42),
    (PELL,[1.03,.89,2.45],[.26,0,1.356],37),
    master.CAMERAS[-1],
    (ISSUE,[2.2,-.67,1.99],[1.236,-.23,1.65],44),
]
DISTANT=[
    ('Practice',PELL,[.54,-1],[0,0,1.],1.65),
    ('Shield edge',PELL,[1,-.43],[.372,-.191,1.314],1.65),
    ('Shoulders',PELL,[1,.83],[.26,0,1.356],22),
    ('Issue',ISSUE,[-.25,-1],[1.236,-.21,1.65],1.65),
    ('Armoury edge',ISSUE,[1,-.53],[1.236,-.21,1.65],1.65),
]


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('out',type=Path)
    root=cli.parse_args().out
    with patch.object(master,'CAMERAS',CLOSE):
        master.run(root/'close')
    with patch.object(switch,'CASES',DISTANT),patch.dict(switch.TARGETS,
            {PELL:{'iron','oak','bronze','straw','cord','wicker','drift','endgrain'},
             ISSUE:{'iron','bronze','oak','endgrain'}}):
        switch.run(root/'distance')
