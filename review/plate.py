"""Front faces from the real placement library, viewed orthographically across the sign blade."""
from compose import *
from heraldry import groups
from heraldry import boards
out=Path(sys.argv[1]);site=[];labels=[]
for j,(key,services) in enumerate(groups.items()):
 name=services.split()[0]
 site.append(dict(id=key,recipe='sign',pose=[-2,1.483*(j%5-2)+.537,(1.5-j//5)*1.378+.526,0],parameters=dict(service_id=name,z=0,board=list(boards)[j%3])))
 labels.append([key,name])
publish(dict(site=site),out)
(out/'views.json').write_text(json.dumps({'Emblems':[[5.6,0,0],[-2,0,0],-7.69]}))
(out/'labels.json').write_text(json.dumps(labels))
