"""Rebuild the exact old-layout game-profile room controls, then add the shelf."""
from contextlib import chdir
from pathlib import Path
import argparse
import os
import shutil
import sys

parser = argparse.ArgumentParser()
parser.add_argument('path', type=Path)
a = parser.parse_args()
root = a.path.resolve()
root.mkdir(parents=True, exist_ok=False)
site = Path('work/Thorn').resolve()
kit = Path('cities/thorn/workshop/construction').resolve()
sys.path[:0] = [str(kit), str(site/'src')]
os.environ['KIT_PROFILE'] = 'game'
os.environ['SOIL_PLAN'] = str(Path('cities/thorn/soil.json').resolve())
if os.getenv("DRES_SHELF_OVERRIDE"):
    sys.path.insert(0, os.environ["DRES_SHELF_OVERRIDE"])
import dres_control
import shelf_trial

shutil.copyfile('kits/materials/scales.json', root/'scales.json')
shutil.copyfile(site/'survey/plan.json', root/'plan.json')
shutil.copyfile('cities/gideon/homestead.json', root/'homestead.json')
shutil.copytree(site/'plans', root/'plans')
with chdir(root):
    dres_control.ROOMS = ('HomeThorn_Ulvarys', 'HomeThorn_Riana')
    dres_control.bake(root/'base')

shelf_trial.ROOMS = root/'base'
shelf_trial.run(root/'revised')
