"""Replay the isolated Canal25 room from work/Thorn. Never replace the site atlas."""
from pathlib import Path
import sys
from unittest.mock import patch
import dres_control
import dres_section
import thorn_rooms

if __name__ == '__main__':
    from dres_workbay import section
    b,_,_=section()
    with patch.object(thorn_rooms, 'Cell', dres_section.Domestic):
        thorn_rooms.bake_one(Path(sys.argv[1]), b, dres_control.exterior(b),
                             dres_control.read('../../kits/materials/scales.json'))
