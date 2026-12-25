"""Give a change folder every texture its models name, and say so when one is missing.

    cd <a folder made by tools/change.sh> && python <repo>/tools/textures.py [FOLDER of textures made before]

A texture in FOLDER is copied when it is younger than the sheet it was made from; the others are made here. Exits 1 if a model still
names a texture that is not there."""
import re,shutil,sys
from pathlib import Path
sys.path[:0]=['src']
def named(folder):
 """The textures the models under a folder ask for."""
 return {m.decode().lower() for f in Path(folder).rglob('*.nif') for m in re.findall(rb'textures\\[A-Za-z0-9_\\]*?\\([A-Za-z0-9_]+)\.dds',f.read_bytes(),re.I)}
def missing(folder):
 return named(folder)-{f.stem.lower() for f in Path(folder).rglob('*.dds')}
def main(made=None):
 import dds,leaf_transfer
 have={f.stem.lower():f for f in Path(made).rglob('*.dds')} if made else {}
 with leaf_transfer.bindings(True):          # the leaf cards' finish is known only inside this
  for t in sorted(missing('Data')):
   sheet=Path('materials',t+'.png')
   if t in have and have[t].stat().st_mtime>sheet.stat().st_mtime:shutil.copyfile(have[t],dds.out/(t+'.dds'))
   else:dds.emit(t.removesuffix('_n'),t.endswith('_n'))
 left=missing('Data');print(len(named('Data')),'textures named, missing:',' '.join(sorted(left)) or 'none');return bool(left)
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
