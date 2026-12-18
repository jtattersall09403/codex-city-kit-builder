"""Compose the common screenshot brief or audit a saved text prompt."""
from pathlib import Path
import argparse
START='A Skyrim Special Edition in-game screenshot, HUD hidden.'
# Briefs saved before the opening changed stay valid.
LEGACY='An in-game screenshot from a Skyrim mod,'
DETAIL='Generate it at the exact resolution and level of mesh detail and triangle poly count level that Skyrim SE uses'
# A plain study undersells the kit. Hold the engine budget and ask for the fullest build inside it.
DENSE='Show a dense, finished build: buildings joined to their neighbours and hosts with no gaps, deep worked relief on stone, brick, plaster and timber joinery, layered wear and damp, and abundant fixed street dressing'
# The engine wording makes some generators simplify. The reference form trades the budget for surface and dressing ideas.
REFERENCE='A highly detailed architectural environment reference,'
RICH='Show a dense, finished build: buildings joined to their neighbours and hosts with no gaps, deep worked relief on stone, brick, plaster and timber joinery, layered wear and damp, and abundant fixed street dressing. No logos, franchise emblems or lettering'
def compose(scene,occupied=True,reference=False,place='',dressing=''):
 # A study without the site's own building culture drifts to stock fantasy. Lead the scene with it.
 if place.strip():scene=f'{place.strip().rstrip(".")}. {scene}'
 if not scene.strip():raise ValueError('Describe the site and viewpoint')
 scale='Include an ordinary 1.83 m adult standing on the shared ground plane for scale.' if occupied else 'Keep the space unoccupied. No living staff or working lights.'
 if reference:return f'{REFERENCE} {scene.strip().rstrip(".")}. {RICH}. {scale} No labels or cinematic depth of field.'
 # Naming six to eight fixed items gets them drawn. The engine wording alone made generators strip the scene.
 items=f': {dressing.strip().rstrip(".")}' if dressing.strip() else ''
 return f'{START} {scene.strip().rstrip(".")}. {DENSE}{items}. {scale} No logos, franchise emblems, banners with symbols or lettering. No labels or cinematic depth of field.'
def valid(s):return s.strip().startswith(START) and DENSE in s or s.strip().startswith(LEGACY) and DETAIL in s or s.strip().startswith(REFERENCE) and RICH in s
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('scene',nargs='?');p.add_argument('--empty',action='store_true');p.add_argument('--place',default='',help='the site style paragraph: builders, period, materials, climate and what to exclude');p.add_argument('--dressing',default='',help='six to eight fixed dressing items to name');p.add_argument('--reference',action='store_true',help='detail study without the engine budget');p.add_argument('--check',type=Path)
 a=p.parse_args()
 if a.check:
  if not valid(a.check.read_text()):p.error('missing screenshot opening or dense build sentence')
 elif a.scene:print(compose(a.scene,not a.empty,a.reference,a.place,a.dressing))
 else:p.error('supply a scene or a prompt to check')
