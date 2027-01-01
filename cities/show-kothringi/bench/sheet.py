import sys
from PIL import Image
# sheet.py OUT COLS W files...
out,c,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); F=sys.argv[4:]
I=[Image.open(f).convert('RGB') for f in F]; I=[i.resize((w,round(i.height*w/i.width))) for i in I]; h=max(i.height for i in I)
S=Image.new('RGB',(c*w,-(-len(I)//c)*h))
for k,i in enumerate(I): S.paste(i,(k%c*w,k//c*h))
S.save(out,quality=88)
