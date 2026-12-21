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
# These clauses travel with the saved brief so an audit can distinguish the two views.
VIEWS={
 'city': 'Show continuous runs of houses sharing party walls, turning corners and enclosing blocks. Build across the full depth to the rear boundary except where deliberate open spaces intervene. Give every street, alley, court, yard and other open space its own enclosing edges, focal feature, activity, ground material, permanent dressing and clear route. Resolve even narrow strips of ground.',
 'space': 'Show this outdoor space at eye height within the same city. Match the joined frontages, corners, entrances and sightlines in the overall view. Frame its focal feature and show the work or gathering it serves through permanent dressing. Show the ground material and drainage from edge to edge, with a clear route through the space and to each door.',
}
def compose(scene,occupied=True,reference=False,place='',dressing='',view=None):
 # A study without the site's own building culture drifts to stock fantasy. Lead the scene with it.
 if place.strip():scene=f'{place.strip().rstrip(".")}. {scene}'
 if not scene.strip():raise ValueError('Describe the site and viewpoint')
 scale='Include an ordinary 1.83 m adult standing on the shared ground plane for scale.' if occupied else 'Keep the space unoccupied. No living staff or working lights.'
 scene=scene.strip().rstrip('.')+'.'
 if view:scene+=' '+VIEWS[view]
 if reference:
  if dressing.strip():scene+=f' Include {dressing.strip().rstrip(".")}.'
  return f'{REFERENCE} {scene} {RICH}. {scale} No labels or cinematic depth of field.'
 # Naming six to eight fixed items gets them drawn. The engine wording alone made generators strip the scene.
 items=f': {dressing.strip().rstrip(".")}' if dressing.strip() else ''
 return f'{START} {scene} {DENSE}{items}. {scale} No logos, franchise emblems, banners with symbols or lettering. No labels or cinematic depth of field.'
def valid(s,view=None):
 s=s.strip()
 header=any(s.startswith(start) and required in s for start,required in ((START,DENSE),(LEGACY,DETAIL),(REFERENCE,RICH)))
 return header and (view is None or VIEWS[view] in s)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('scene',nargs='?');p.add_argument('--empty',action='store_true');p.add_argument('--place',default='',help='the site style paragraph: builders, period, materials, climate and what to exclude');p.add_argument('--dressing',default='',help='six to eight fixed dressing items to name');p.add_argument('--reference',action='store_true',help='detail study without the engine budget');p.add_argument('--check',type=Path)
 views=p.add_mutually_exclusive_group()
 views.add_argument('--city',dest='view',action='store_const',const='city',help='whole city with joined blocks and designed open spaces')
 views.add_argument('--space',dest='view',action='store_const',const='space',help='one named outdoor space at eye height')
 a=p.parse_args()
 if a.check:
  if not valid(a.check.read_text(),a.view):p.error('missing study opening, dense build sentence or requested view instructions')
 elif a.scene:print(compose(a.scene,not a.empty,a.reference,a.place,a.dressing,a.view))
 else:p.error('supply a scene or a prompt to check')
