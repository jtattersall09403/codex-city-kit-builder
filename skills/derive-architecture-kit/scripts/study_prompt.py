"""Compose the common screenshot brief or audit a saved text prompt."""
from pathlib import Path
import argparse
START='An in-game screenshot from a Skyrim mod,'
DETAIL='Generate it at the exact resolution and level of mesh detail and triangle poly count level that Skyrim SE uses'
def compose(scene,occupied=True):
 if not scene.strip():raise ValueError('Describe the site and viewpoint')
 scale='Include an ordinary 1.83 m adult standing on the shared ground plane for scale.' if occupied else 'Keep the space unoccupied. No living staff or working lights.'
 return f'{START} {scene.strip().rstrip(".")}. {DETAIL}. {scale} HUD hidden. No labels or cinematic depth of field.'
def valid(s):return s.strip().startswith(START) and DETAIL in s
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('scene',nargs='?');p.add_argument('--empty',action='store_true');p.add_argument('--check',type=Path)
 a=p.parse_args()
 if a.check:
  if not valid(a.check.read_text()):p.error('missing screenshot opening or exact detail sentence')
 elif a.scene:print(compose(a.scene,not a.empty))
 else:p.error('supply a scene or a prompt to check')
