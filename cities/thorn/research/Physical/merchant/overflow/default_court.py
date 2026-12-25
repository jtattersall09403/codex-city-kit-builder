"""Prove opt-in changes leave baseline uncut court unchanged."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from cistern_probe import digest, triangles
import cistern_court as cc
import roomkit
from probe_overflow import MATS
from hashlib import sha256
import roomcheck
import numpy as np
with TemporaryDirectory() as d:
    d=Path(d)
    atlas=d/'atlas'
    city,counts=roomkit.bake(d,{'Runoff':cc.court},[['Runoff',0,0,0,0,'Street surfaces',1,1,1]],roomkit.read(MATS/'index.json'),interior=False)
    print(json.dumps({'source':digest(Path(cc.__file__)),'atlas':{k:digest(atlas/k) for k in ['city.json','city0.bin','city1.bin']},'counts':counts,'collision':sha256(np.ascontiguousarray(roomcheck.geometry(atlas,city,'collision')).tobytes()).hexdigest()},indent=1))
