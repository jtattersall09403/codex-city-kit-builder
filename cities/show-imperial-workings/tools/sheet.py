"""sheet.py out.jpg cols width a.jpg b.jpg ..."""
import sys
from PIL import Image
o,c,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); I=[Image.open(f).convert('RGB') for f in sys.argv[4:]]; h=max(int(w*i.height/i.width) for i in I); r=-(-len(I)//c); S=Image.new('RGB',(c*w,r*h))
for k,i in enumerate(I): S.paste(i.resize((w,int(w*i.height/i.width))),((k%c)*w,(k//c)*h))
S.save(o,quality=88); print(S.size)
