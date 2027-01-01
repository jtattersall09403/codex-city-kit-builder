# contact.py OUT.jpg COLUMNS WIDTH picture...: several pictures on one sheet
import sys
from PIL import Image
o, n, w, *P = sys.argv[1:]; n, w = int(n), int(w); I = [Image.open(p).convert('RGB') for p in P]; I = [i.resize((w, round(w*i.height/i.width))) for i in I]; h = max(i.height for i in I)
s = Image.new('RGB', (w*n, h*((len(I)+n-1)//n)))
for k, i in enumerate(I): s.paste(i, (w*(k % n), h*(k//n)))
s.save(o, quality=88)
