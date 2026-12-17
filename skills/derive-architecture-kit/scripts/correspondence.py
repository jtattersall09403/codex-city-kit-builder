"""Pair every study tile with an explicitly chosen feature in an actual camera."""
import argparse
from collections import Counter
import hashlib
from io import BytesIO
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory
from PIL import Image, ImageDraw, ImageFont, ImageOps

CELLS = tuple(col + str(row) for row in (1,2,3) for col in 'ABCD')
BG, GOLD, INK, WARN = '#132022', '#e9c98e', '#f6efde', '#ffaf80'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def unique(entries):
    result = {}
    for key,value in entries:
        if key in result:
            raise ValueError('Duplicate field '+key)
        result[key] = value
    return result


def parse(raw):
    data = json.loads(raw, object_pairs_hook=unique)
    if not isinstance(data,dict) or set(data)!=set(CELLS):
        raise ValueError('Supply exactly A1 through D3, once each')
    for key,match in data.items():
        if not isinstance(match,dict):
            raise ValueError(key+' must be an object')
        for name in ('feature','note'):
            if not isinstance(match.get(name),str) or not match[name].strip():
                raise ValueError(key+' needs a '+name)
        for name in ('missing','unavailable'):
            if type(match.setdefault(name,False)) is not bool:
                raise ValueError(key+' needs a boolean '+name)
        defects = match.setdefault('defects',[])
        if not isinstance(defects,list) or not all(isinstance(s,str) and s.strip() for s in defects):
            raise ValueError(key+' defects must be a list of observations')
        if not isinstance(match.setdefault('measurements',{}),dict):
            raise ValueError(key+' measurements must be an object')
        if match['unavailable']:
            if match['missing'] or match.get('image') or match.get('rect'):
                raise ValueError(key+' unavailable evidence cannot claim feature absence or a crop')
        elif not isinstance(match.get('image'),str) or not match['image'].strip():
            raise ValueError(key+' needs an actual frame')
    json.dumps(data,allow_nan=False)
    return data


def study_box(cell,size):
    x,y = 'ABCD'.index(cell[0]),int(cell[1])-1
    w,h = size
    if w<4 or h<3:
        raise ValueError('Study smaller than its 4 by 3 grid')
    return x*w//4,y*h//3,(x+1)*w//4,(y+1)*h//3


def actual_box(cell,rect,size):
    if not isinstance(rect,list) or len(rect)!=4 or not all(
        type(v) in (int,float) and math.isfinite(v) and 0<=v<=1 for v in rect
    ):
        raise ValueError(cell+' needs a normalized [left, top, width, height] rectangle')
    x,y,w,h = rect
    if w<=0 or h<=0 or x+w>1+1e-12 or y+h>1+1e-12:
        raise ValueError(cell+' rectangle falls outside the actual image')
    W,H = size
    left,top = math.floor(round(x*W,10)),math.floor(round(y*H,10))
    right,bottom = min(W,math.ceil(round((x+w)*W,10))),min(H,math.ceil(round((y+h)*H,10)))
    if right<=left or bottom<=top:
        raise ValueError(cell+' crop contains no pixels')
    return left,top,right,bottom


def source(path,out):
    path = Path(path).resolve()
    raw = path.read_bytes()
    sha = digest(raw)
    with Image.open(BytesIO(raw)) as original:
        image = ImageOps.exif_transpose(original).convert('RGB')
        archived = 'sources/'+sha+'.'+original.format.lower()
    (out/archived).write_bytes(raw)
    return image,dict(path=str(path),sha256=sha,file=archived,size=list(image.size))


def save(image,out,name):
    path = out/name
    if path.suffix=='.jpg':
        image.save(path,quality=95,subsampling=0)
    else:
        image.save(path)
    return dict(file=name,size=list(image.size),sha256=digest(path.read_bytes()))


def text(image,xy,value,size,width,color=INK):
    try:
        font = ImageFont.truetype('DejaVuSans.ttf',size)
    except OSError:
        font = ImageFont.load_default(size=size)
    draw = ImageDraw.Draw(image)
    value = ' '.join(value.split())[:240]
    if draw.textlength(value,font=font)>width:
        while value and draw.textlength(value+'...',font=font)>width:
            value = value[:-1]
        value += '...'
    draw.text(xy,value,font=font,fill=color)


def fit(canvas,image,area):
    x,y,w,h = area
    frame = ImageOps.contain(image,(w,h),method=Image.Resampling.LANCZOS)
    canvas.paste(frame,(x+(w-frame.width)//2,y+(h-frame.height)//2))


def comparison(cell,match,study,actual,small=False):
    crops = [crop for crop in (study,actual) if crop is not None]
    if small:
        w,h,font = 308,220,15
    else:
        w = max(660,*(max(c.width,min(1280,3*c.width)) for c in crops))
        h = max(500,*(max(c.height,min(1000,3*c.height)) for c in crops))
        font = 23
    canvas = Image.new('RGB',(2*w+3*font,h+6*font),BG)
    text(canvas,(font,font//2),cell+'   '+match['feature'],font,2*w,GOLD)
    right = w+2*font
    text(canvas,(font,2*font),'Study',font,w)
    status = 'No camera evidence' if actual is None else 'Feature absent' if match['missing'] else 'Actual'
    if actual is not None:
        status += '  /  '+Path(match['image']).name
    text(canvas,(right,2*font),status,font,w,WARN if match['missing'] or match['unavailable'] else INK)
    fit(canvas,study,(font,4*font,w,h))
    if actual is not None:
        fit(canvas,actual,(right,4*font,w,h))
    else:
        text(canvas,(right,4*font+h//2),'Capture required',font,w,WARN)
    return canvas


def build(reference,matches,out):
    for child in ('sources','reference','actual','grid','rows'):
        (out/child).mkdir()
    raw = matches.read_bytes()
    assignments = parse(raw)
    (out/'matches.json').write_bytes(raw)
    study,ref = source(reference,out)
    frames,cells = {},{}
    contact = Image.new('RGB',(1440,918),BG)
    report = ['# Feature comparison','','Each study tile has its own camera assignment. Visual approval remains open.','',
              '[Full study and cameras](pair.jpg) · [Selected crops](contact.jpg)','']
    for n,cell in enumerate(CELLS):
        item = assignments[cell]
        box = study_box(cell,study.size)
        tile = study.crop(box)
        record = {**item,'studyBox':box,'referenceTile':save(tile,out,'reference/'+cell+'.png')}
        img = None
        if not item['unavailable']:
            path = Path(item['image']).resolve()
            if path not in frames:
                frame,info = source(path,out)
                if info['sha256']==ref['sha256']:
                    raise ValueError(cell+' points to the study itself')
                frames[path] = frame,info
            frame,info = frames[path]
            actual = actual_box(cell,item.get('rect'),frame.size)
            img = frame.crop(actual)
            record.update(source=info,actualBox=actual,actualTile=save(img,out,'actual/'+cell+'.png'))
        status = 'unavailable' if item['unavailable'] else 'missing' if item['missing'] else 'matched'
        record['status'] = status
        record['zoom'] = save(comparison(cell,item,tile,img),out,'grid/'+cell+'.jpg')
        small = comparison(cell,item,tile,img,True)
        if n%4==0:
            row = Image.new('RGB',(small.width*2,small.height*2),BG)
        row.paste(small,((n%2)*small.width,((n%4)//2)*small.height))
        if n%4==3:
            save(row,out,'rows/'+cell[1]+'.jpg')
        x,y = (n%4)*360,(n//4)*306
        text(contact,(x+9,y+6),cell+'  '+status,17,340,GOLD if status=='matched' else WARN)
        if img is not None:
            fit(contact,img,(x+5,y+34,350,265))
        cells[cell] = record
        report += ['## '+cell+' · '+item['feature'],'','**'+status.capitalize()+'** · [Zoom pair](grid/'+cell+'.jpg)','',
                   item['note'],'']
        if img is not None:
            report += ['Camera '+item['image']+' · pixel bounds '+str(actual),'']
        report += ['- '+d for d in item['defects']]
        if item['measurements']:
            report += ['','~~~json',json.dumps(item['measurements'],indent=2,ensure_ascii=False),'~~~']
        report.append('')
    save(contact,out,'contact.jpg')
    pair = Image.new('RGB',(2000,828),BG)
    text(pair,(20,10),'Study  /  '+Path(reference).name,22,960,GOLD)
    text(pair,(1020,10),'Actual cameras  /  '+str(len(frames)),22,960,GOLD)
    fit(pair,study,(20,54,960,754))
    columns = max(1,math.ceil(math.sqrt(len(frames))))
    w,h = 960//columns,754//max(1,math.ceil(len(frames)/columns))
    for j,(path,(frame,info)) in enumerate(frames.items()):
        x,y = 1020+(j%columns)*w,54+(j//columns)*h
        fit(pair,frame,(x,y,w-6,h-30))
        text(pair,(x,y+h-26),path.name,16,w-6)
    save(pair,out,'pair.jpg')
    missing = [k for k,v in cells.items() if v['missing']]
    unavailable = [k for k,v in cells.items() if v['unavailable']]
    summary = dict(study=ref,matches=dict(path=str(matches.resolve()),file='matches.json',sha256=digest(raw)),
                   coordinates='Top-left origin. Pixel bounds are left, top, right exclusive, bottom exclusive.',
                   cells=cells,missing=missing,unavailable=unavailable,status='review required',
                   counts=dict(Counter(r['status'] for r in cells.values())))
    report[4:4] = ['Absent features · '+(', '.join(missing) or 'None recorded'),
                   '','Evidence unavailable · '+(', '.join(unavailable) or 'None recorded'),'']
    (out/'report.md').write_text('\n'.join(report)+'\n',encoding='utf-8')
    (out/'manifest.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')
    (out/'files.sha256').write_text(checksums(out))
    return summary


def checksums(directory):
    return ''.join(digest(p.read_bytes())+'  '+p.relative_to(directory).as_posix()+'\n'
                   for p in sorted(directory.rglob('*')) if p.is_file() and p!=directory/'files.sha256')


def verify(directory):
    directory = Path(directory)
    if checksums(directory)!=(directory/'files.sha256').read_text():
        raise ValueError('Evidence files changed, missing or unexpected')
    return json.loads((directory/'manifest.json').read_text(encoding='utf-8'))


def run(reference,matches,destination):
    target = Path(destination)
    if target.exists() or target.is_symlink():
        raise FileExistsError('Choose a new comparison directory')
    target.parent.mkdir(exist_ok=True,parents=True)
    with TemporaryDirectory(dir=target.parent) as folder:
        temp = Path(folder)
        result = build(Path(reference),Path(matches),temp)
        target.mkdir()
        for child in temp.iterdir():
            child.rename(target/child.name)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify',type=Path,metavar='DIRECTORY')
    parser.add_argument('paths',nargs='*',metavar='PATH')
    args = parser.parse_args()
    if (args.verify and args.paths) or (not args.verify and len(args.paths)!=3):
        parser.error('Use STUDY MATCHES NEW_DIRECTORY or --verify DIRECTORY')
    try:
        report = verify(args.verify) if args.verify else run(*args.paths)
    except (ValueError,OSError) as error:
        parser.error(str(error))
    print('Reference coverage 12/12',report['counts'],'· review required')


if __name__=='__main__':
    main()
