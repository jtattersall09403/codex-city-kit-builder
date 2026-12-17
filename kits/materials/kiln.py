"""Joint-free fired ware and weathered paving. Use on individual shaped solids.
Millimetres above the pressed bed, with no baked joints or roof undulations.
"""
from surface_core import *
meta.update(json.load(open('materials/index.json')))
sand=noise(477)*.46+noise(221)*.29+fine*.29
frit=sat((sand-1.053)*2.112)
gas=sat((-sand-.35*mid-1.072)*1.792)
hand=noise(8,62)*.421+noise(17,127)*.253
knife=sat(.413*noise(17,417)+.22*noise(11,132)+.158*hand-.487)
ash=sat(.42*noise(14)+.247*coarse+.174*mid+.051*fine-.268)
burn=sat(.56*noise(6)+.244*mid+.169*fine-.413)
clod=.548*rock+.158*sand+.213*hand-.414*gas+.283*frit-.22*knife
tone=.942+.062*coarse+.082*mid+.094*sand+.058*hand-.125*gas+.153*frit-.102*knife-.18*burn
for name,rgb in [('fired',(142,89,67)),('smoked',(102,69,55))]:
 out(name,rgb,clod,tone,1.283,32,ash[:,:,None]*np.array([18,22,26],'f')+burn[:,:,None]*np.array([-4,1,8],'f'))
out('worn',(106,100,86),rock*1.248-.83*gas-.377*knife+.35*hand,.964+.099*coarse+.086*mid+.102*fine-.17*gas-.13*chip-.148*ash,1.701,67,lichen)
Path('materials/index.json').write_text(json.dumps(meta,indent=1))
