from surface_core import *
from base_fields import generate
# Opt in through the site's own recipe manifest. Preserve previous bakes.
manifest=Path('plans/kit.json')
recipes=json.loads(manifest.read_text()).get('materialRecipes',[]) if manifest.is_file() else []
if (not isinstance(recipes,list) or any(k not in ('gilt','dreslime','dresochre') for k in recipes)
    or len(recipes)!=len(set(recipes))):
 raise ValueError(f'{manifest}: invalid optional materialRecipes {recipes!r}')
generate()
x=u*10+mid*.009
y=v*7+mid*.008
pan=np.cos(x*6.28318)
a=fract(y)
lip=sat(a*12)*sat((1-a)*40)
out('clay',(139,80,55),9*pan+13*a+lip*4+rock*.5,t*(.75+.18*lip+.07*pan+.09*noise(10,7)),2,41,lichen)
# longitudinal fibres, heartwood growth, local checks
grain=noise(168,5)*.64+noise(421,12)*.51+noise(752,39)*.31
r=np.cos((u*86+noise(9,3)*2+noise(48,7)*.21+grain*.12)*6.28318)
groove=sat(-grain*1.1-1)*sat(noise(30,4)+.26)
wood=grain*.52+fine*.16+r*.26-groove*2.3
for k,c in dict(oak=(96,65,45),cedar=(143,105,69),straw=(175,142,88)).items():
 out(k,c,wood*(2 if k=='straw' else 1),1+.13*coarse+.16*grain+.065*r+.086*fine-.41*groove,2,35)
from forgeskin import recipe as metal
for k in ('iron','bronze'):
 out(*metal(k,N))
if 'gilt' in recipes:
 from gilt import recipe as gilt_sheet
 out(*gilt_sheet(N))
for _wash in ('dreslime','dresochre'):
 if _wash in recipes:
  from dres_wash import recipe as _interior_wash
  out(*_interior_wash(_wash,N))
Path('materials/index.json').write_text(json.dumps(meta,indent=1))
