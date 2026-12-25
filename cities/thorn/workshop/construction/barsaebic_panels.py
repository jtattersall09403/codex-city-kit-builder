"""Native crops unaltered, aligned in six-column comparisons per study cell."""
from PIL import Image,ImageDraw
from pathlib import Path
import sys
def make(root,out):
    root,out=Path(root),Path(out)
    out.mkdir(exist_ok=True,parents=True)
    for c in (f'{u}{r}' for r in (1,2,3) for u in 'ABCD'):
        refs=Image.open(root/'near-finish'/'reference'/f'{c}.png')
        frames=[Image.open(root/k/'actual'/f'{c}.png') for k in ('near-finish','mid-finish','near-grey','mid-grey')]
        w=max(362,refs.width,*(p.width for p in frames));h=max(refs.height,*(p.height for p in frames))
        board=Image.new('RGB',(3*w+16,2*(h+25)+8),'#132022');d=ImageDraw.Draw(board)
        for i,p in enumerate((refs,frames[0],frames[1],refs,frames[2],frames[3])):
            x=i%3*w+4;y=i//3*(h+25)+4
            board.paste(p,(x+(w-p.width)//2,y+20))
            d.text((x+8,y+3),f'{c} '+['Study','Actual finish near','Actual finish mid','Study','Actual grey near','Actual grey mid'][i],fill='white')
        board.save(out/(c+'.jpg'),quality=96,subsampling=0)
if __name__=='__main__':make(*sys.argv[1:])
