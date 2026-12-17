"""Archive local source sheets and optional map measurements for a new site.

python tools/reference.py --input new/references.json --output new/reference
python tools/reference.py --input new/brief.md --output new/written
python tools/reference.py --verify new/reference
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
from tempfile import TemporaryDirectory


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique(pairs):
    result = {}
    for name, value in pairs:
        require(name not in result, 'Duplicate JSON key '+name)
        result[name] = value
    return result


def identifier(value, seen):
    require(isinstance(value, str) and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,79}', value),
            'Use short IDs with letters, numbers, hyphens and underscores')
    require(value.lower() not in seen, 'Duplicate ID '+value)
    seen.add(value.lower())
    return value


def text(value, name):
    require(isinstance(value, str) and value.strip(), 'Expected text for '+name)
    return value


def number(value):
    require(type(value) in (int,float) and math.isfinite(value), 'Expected a finite number')
    return value


def point(value, size=None):
    require(isinstance(value,list) and len(value)==2, 'Expected an [x,y] pair')
    x,y = map(number,value)
    if size:
        require(0<=x<=size[0] and 0<=y<=size[1], 'Measurement outside image')
    return [x,y]


def records(data, key):
    rows = data.get(key, [])
    require(isinstance(rows,list) and all(isinstance(r,dict) for r in rows), 'Expected a list of '+key)
    return rows


def calibration(data, size):
    """Fit one uniform scale with a supplied heading. Keep holdouts out of every fit."""
    north = data.get('north')
    if 'northUp' in data:
        require(type(data['northUp']) is bool, 'northUp must be a boolean')
        if data['northUp']:
            require(north is None or north==[0,-1], 'Conflicting north settings')
            north = [0,-1]
        else:
            require(north!=[0,-1], 'Conflicting north settings')
    if north is not None:
        nx,ny = point(north)
        length = math.hypot(nx,ny)
        require(length>0, 'North vector must be nonzero')
        north = [nx/length,ny/length]
    controls,anchors = [],[]
    used = set()
    for row in records(data,'controls'):
        a,b = point(row.get('a'),size),point(row.get('b'),size)
        metres = number(row.get('metres'))
        require(a!=b and metres>0,'Control must have positive pixel and measured lengths')
        controls.append(dict(row,pixels=math.dist(a,b),holdout=row.get('holdout',False)))
    for row in records(data,'anchors'):
        identifier(row.get('id'),used)
        pixel = point(row.get('pixel'),size)
        metres = point(row.get('metres'))
        anchors.append(dict(row,pixel=pixel,metres=metres,holdout=row.get('holdout',False)))
    for row in controls+anchors:
        require(type(row['holdout']) is bool,'holdout must be a boolean')
    fit = [r for r in controls if not r['holdout']]
    pins = [r for r in anchors if not r['holdout']]
    scale = data.get('metresPerPixel')
    if scale is not None:
        require(number(scale)>0, 'Scale must be positive')
        method = 'supplied'
    elif fit:
        scale = sum(r['pixels']*r['metres'] for r in fit)/sum(r['pixels']**2 for r in fit)
        method = 'least squares through origin'
    else:
        method = 'unmeasured'
    result = dict(north=north,metresPerPixel=scale,method=method,controls=controls,anchors=anchors,
                  fitBaselines=len(fit) if method=='least squares through origin' else 0)
    if scale is None:
        return result
    for row in controls:
        row['projectedMetres'] = row['pixels']*scale
        row['residualMetres'] = row['projectedMetres']-row['metres']
    if not pins or north is None:
        return result
    nx,ny = north
    # Pixel coordinates increase down the image. Rotate north clockwise to get east.
    axes = [[-ny*scale,nx*scale],[nx*scale,ny*scale]]
    offset = [sum(r['metres'][i]-sum(a*b for a,b in zip(r['pixel'],axis)) for r in pins)/len(pins)
              for i,axis in enumerate(axes)]
    result.update(pixelToEastNorth=[axis+[origin] for axis,origin in zip(axes,offset)],fitAnchors=len(pins))
    for row in anchors:
        predicted = [sum(a*b for a,b in zip(row['pixel'],axis))+origin for axis,origin in zip(axes,offset)]
        row['projectedMetres'] = predicted
        row['residualMetres'] = [a-b for a,b in zip(predicted,row['metres'])]
        row['errorMetres'] = math.dist(predicted,row['metres'])
    return result


def digest(path):
    with path.open('rb') as file:
        return hashlib.file_digest(file,'sha256').hexdigest()


def png(image, path, root):
    path.parent.mkdir(parents=True,exist_ok=True)
    image.save(path,format='PNG')
    return dict(file=path.relative_to(root).as_posix(),sha256=digest(path),size=list(image.size))


def grid(image, box, root, directory):
    left,top,right,bottom = box
    w,h = right-left,bottom-top
    require(w>=4 and h>=3,'Each source and panel needs at least 4 by 3 pixels')
    cells = {}
    for y in range(3):
        for x,col in enumerate('ABCD'):
            cell = col+str(y+1)
            bounds = [left+x*w//4,top+y*h//3,left+(x+1)*w//4,top+(y+1)*h//3]
            cells[cell] = dict(png(image.crop(bounds),directory/(cell+'.png'),root),box=bounds)
    return cells


def archive(row, seen, base, out):
    from PIL import Image, ImageOps
    key = identifier(row.get('id'),seen)
    path = base/text(row.get('path'),'path')
    kind = text(row.get('kind','artwork'),'kind')
    require(path.is_file(),'Missing source '+str(path))
    raw = path.read_bytes()
    from io import BytesIO
    with Image.open(BytesIO(raw)) as source:
        require(getattr(source,'n_frames',1)==1,'Separate multi-frame images into named sources')
        ext = source.format.lower()
        require(re.fullmatch('[a-z0-9]+',ext),'Unsupported source format')
        saved = out/'sources'/(key+'.'+ext)
        saved.parent.mkdir(exist_ok=True)
        saved.write_bytes(raw)
        orientation = source.getexif().get(274,1)
        image = ImageOps.exif_transpose(source)
        if image.mode not in ('L','LA','RGB','RGBA','I;16'):
            image = image.convert('RGBA' if 'transparency' in image.info or 'A' in image.getbands() else 'RGB')
        w,h = image.size
        result = dict(id=key,kind=kind,originalPath=row['path'],file=saved.relative_to(out).as_posix(),
                      sha256=digest(saved),storedSize=list(source.size),orientation=orientation,size=[w,h],
                      direction=row.get('direction'),credit=row.get('credit'),authority=row.get('authority'),
                      grid=grid(image,(0,0,w,h),out,out/'grid'/key),measurements=calibration(row,image.size),panels=[])
        panel_ids = set()
        for panel in records(row,'panels'):
            name = identifier(panel.get('id'),panel_ids)
            rect = panel.get('rect')
            require(isinstance(rect,list) and len(rect)==4 and all(type(n) is int for n in rect),
                    'Panel rect needs four integer pixel values')
            x,y,width,height = rect
            require(0<=x<x+width<=w and 0<=y<y+height<=h,'Panel outside source')
            box = [x,y,x+width,y+height]
            folder = out/'panels'/key/name
            part = png(image.crop(box),folder/'panel.png',out)
            part.update(id=name,box=box,direction=panel.get('direction',row.get('direction')),
                        grid=grid(image,box,out,folder/'grid'),measurements=calibration(panel,(width,height)))
            result['panels'].append(part)
        return result


def checksums(folder):
    return ''.join(digest(file)+'  '+file.relative_to(folder).as_posix()+'\n'
                   for file in sorted(folder.rglob('*')) if file.is_file() and file!=folder/'files.sha256')


def verify(folder):
    require(not any(path.is_symlink() for path in folder.rglob('*')),'Unexpected symbolic link')
    require(checksums(folder)==(folder/'files.sha256').read_text(encoding='utf8'),'Missing, added or changed reference files')
    return json.loads((folder/'summary.json').read_text(encoding='utf8'))


def ingest(manifest, output, kind=None):
    manifest,output = Path(manifest),Path(output)
    require(not output.exists() and not output.is_symlink(),'Choose a fresh reference folder')
    ext = manifest.suffix.lower()
    direct = ext in {'.jpg','.jpeg','.webp','.png','.tiff','.tif','.bmp'}
    require(not kind or direct,'Use --kind only with one direct image')
    raw = None if direct else manifest.read_bytes()
    if ext=='.json':
        data = json.loads(raw.decode('utf-8-sig'),object_pairs_hook=unique)
        require(isinstance(data,dict),'Expected a JSON object')
        json.dumps(data,allow_nan=False)
    elif direct:
        data = dict(name=manifest.stem,sources=[dict(id='source',path=manifest.name,kind=kind or 'artwork')])
    else:
        require(ext in ('.txt','.md'),'Supply a JSON manifest, single raster image or a written .md or .txt brief')
        data = dict(name=manifest.stem,brief=raw.decode('utf-8-sig'))
    name = text(data.get('name',manifest.stem),'name')
    rows = records(data,'sources')
    if not rows or 'brief' in data:
        text(data.get('brief'),'brief')
    output.parent.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as tmp:
        stage = Path(tmp)
        seen = set()
        sources = [archive(row,seen,manifest.parent,stage) for row in rows]
        if direct:
            file = stage/sources[0]['file']
        else:
            file = stage/('input'+ext)
            file.write_bytes(raw)
        summary = dict(schema=1,name=name,brief=data.get('brief'),input=dict(file=file.relative_to(stage).as_posix(),sha256=digest(file)),
                       status='Reference only. Geometry and visual review pending.',
                       coordinates='EXIF-oriented pixel edges from top left. Right and bottom edges exclusive. Grid boxes use source coordinates. Panel measurements use panel-local pixels.',
                       sources=sources,totals=dict(sources=len(sources),panels=sum(len(s['panels']) for s in sources),
                                                  sourceCells=12*len(sources),panelCells=12*sum(len(s['panels']) for s in sources)))
        (stage/'summary.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf8')
        (stage/'files.sha256').write_text(checksums(stage),encoding='utf8')
        output.mkdir()
        for child in stage.iterdir():
            child.rename(output/child.name)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    choice = parser.add_mutually_exclusive_group(required=True)
    choice.add_argument('--input',type=Path)
    choice.add_argument('--verify',type=Path)
    parser.add_argument('--output',type=Path)
    parser.add_argument('--kind',help='source kind when --input points directly at an image')
    args = parser.parse_args()
    if bool(args.input)!=bool(args.output) or (args.verify and args.kind):
        parser.error('Supply --input and --output together or use --verify alone')
    try:
        summary = verify(args.verify) if args.verify else ingest(args.input,args.output,args.kind)
    except (OSError,ValueError,OverflowError,ImportError) as error:
        parser.error(str(error))
    print(json.dumps(dict(name=summary['name'],totals=summary['totals'],status=summary['status']),ensure_ascii=False))


if __name__=='__main__':
    main()
