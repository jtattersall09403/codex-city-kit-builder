"""Publish allowlisted review captures. From Gideon run python src/stills.py
or add --watch 20 to keep the atlas current. Use --sheet for a contact sheet
of changes since the last sheet. No Blender install or network required.
"""
import argparse,hashlib,json,os,re,tempfile,time
from collections import Counter
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'atlas/stills'
SCRATCH=ROOT.parent/'scratch'
STUDIES=set('Arena Cloister Coaster Corner Court Footway Forge Gate Hamlet House Huddle Lodge Newel Quay Street Terraces Trader Twin Archive HearingHall RuctionHall Home HomeSE Merchant Gaol GaolScreen Haunted SmithSkyrim SmithWorkshop Smithy Bathhouse SaltHold CoastHold RiverCabin PlaitCabin LodgeInterior OutshutInterior Dibellaseum CloisterInterior Herbalist Custody CouncilSeat Company Dyer Weaver'.split())
LANES={'quay':'Quay','arena':'Arena','street':'Street','rear':'Rear passages','performance':'Performance','skyline':'Skyline','spacing':'Spacing'}
# Unlogged render operators use separate passes. Never glob unrelated scratch files,
# references, contact sheets or grid crops, even when their dimensions match.
STREET={'01':'Pin Curve Oval Cut Drain Scroll','02':'Mask Curve Oval Drain','Trader':'East Sales Trader','Merchant':'Sales Merchant Trader','Shop':'Loft Stair Store Return Hearth','Store':'Loft Stair Store Return Hearth','Dungeon':'Shaft Gatehouse Descent Gallery GaolCell Sluice Cistern Return'}
LEGACY={'24t':'Twin','27s':'Shop','28s':'Shop','58Store':'Loft Sales Stair Store Hearth','58Cabin':'Trader TraderDoor Visitor','59Rooms':'Merchant Sales Reverse Trader Visitor Lighter Coast SaltTrap'}
PASS=re.compile(r'[A-Za-z0-9][A-Za-z0-9_-]{0,70}')
def safe(p):
 return not p.is_symlink() and p.resolve()==p.absolute() and p.is_file()
def contents(path,default):
 if not safe(path):return default
 try:return json.loads(path.read_text())
 except (OSError,ValueError):return default
def atomic(dest,data):
 if dest.exists() and dest.read_bytes()==data:return
 with tempfile.NamedTemporaryFile(dir=dest.parent,delete=False) as f:
  f.write(data);tmp=Path(f.name)
 tmp.chmod(0o644);tmp.replace(dest)
def encoded(value):return json.dumps(value,ensure_ascii=True,separators=(',',':')).encode()
def roots():
 yield 'City',ROOT
 for k,label in LANES.items():
  base=SCRATCH/k
  for p in (base/'Gideon',base,base/'rooms/Gideon'):
   if (p/'Review').is_dir() or (p/'atlas/rooms').is_dir():yield label,p

def room_captures():
 # Only ingest exact camera receipts. Neither comparison sources nor individual
 # tiles belong in this lane. Keep prior labels stable when the roomset moves.
 from datetime import datetime
 archive=ROOT/'Review/RoomEvidence'
 rows=[]
 for receipt in (archive/'records').glob('*.json'):
  record=contents(receipt,{})
  if not record:continue
  payload={k:v for k,v in record.items() if k!='time'}
  digest=hashlib.sha256(json.dumps(payload,separators=(',',':'),sort_keys=True).encode()).hexdigest()
  if digest!=receipt.stem:continue
  try:
   image=record['image'];shell=record['shell'];view=record['camera'];label=record['label']
   if not re.fullmatch(r'[0-9a-f]{64}',image) or not all(PASS.fullmatch(n) for n in (shell,view,label)):continue
   if view not in record['log']['views']:continue
   stamp=int(datetime.fromisoformat(record['time']).timestamp()*1000)
   rows.append((stamp,label+'.'+shell,view,image,record['log']))
  except (ValueError,KeyError,TypeError):continue
 seen={}
 for stamp,batch,view,image,settings in sorted(rows,key=lambda row:row[:4]):
  if (batch,view) in seen:
   if seen[batch,view]==image:continue
   batch+='.'+image[:8]
  seen[batch,view]=image
  yield 'City',batch,view,archive/'frames'/(image+'.png'),dict(image=image,settings=settings,stamp=stamp)

def captures():
 archived=set()
 for row in room_captures():
  archived.add(row[:3]);yield row
 for lane,root in roots():
  review=root/'Review';log=review/'actions.jsonl'
  sources={}
  if safe(log):
   for line in log.read_text().splitlines():
    try:row=json.loads(line)
    except ValueError:continue # an active renderer may be appending
    if row.get('type')!='capture':continue
    m=re.fullmatch(r'Review/([\w-]+)/([\w-]+)\.png',row['path'])
    if m and m[2]==row['view'] and m[1]!='Studies':
     sources[m[1],m[2]]=row
  if lane=='City':
   for name in STUDIES:sources['Studies',name]={}
  rooms=root/'atlas/rooms'
  names=set()
  for obj in contents(rooms/'index.json',{}).values():
   shell=obj['shell']
   if not PASS.fullmatch(shell):continue
   for view in obj['views']:
    if not PASS.fullmatch(view):continue
    names.add(view)
    for f in (rooms/shell/'Review').glob('*/'+view+'.png'):
     if PASS.fullmatch(f.parent.name) and (lane,f.parent.name+'.'+shell,view) not in archived:
      yield lane,f.parent.name+'.'+shell,view,f,{}
  for folder in review.iterdir() if review.is_dir() else ():
   name=folder.name
   if not PASS.fullmatch(name) or not folder.is_dir():continue
   extra=set()
   if lane=='Street':extra.update(STREET.get(name,'').split())
   if lane=='City':
    extra.update(LEGACY.get(name,'').split())
    if re.fullmatch(r'[0-9]+(?:R|Rooms|Cabin|Store|Arena|Gaol|Interiors)?',name):extra.update(names)
   for view in extra:sources.setdefault((name,view),{})
  for (batch,view),row in sources.items():
   if PASS.fullmatch(batch) and PASS.fullmatch(view):
    yield ('AI studies' if batch=='Studies' else lane),batch,view,review/batch/(view+'.png'),row

def save_jpeg(im,dest,quality):
 if dest.is_file():return
 with tempfile.NamedTemporaryFile(dir=OUT,delete=False) as f:
  im.save(f,format='JPEG',quality=quality,subsampling=0 if quality>90 else 2)
  tmp=Path(f.name)
 tmp.chmod(0o644);tmp.replace(dest)

def publish():
 OUT.mkdir(parents=True,exist_ok=True)
 old=contents(OUT/'catalogue.json',[])
 cache={item['key']:item for item in old}
 items={}
 for lane,batch,view,path,row in captures():
  if not safe(path):continue
  key='/'.join([lane,batch,view]);prev=cache.get(key)
  try:
   stat=path.stat()
   settings=row.get('settings',{})
   token=hashlib.sha256(f"{stat.st_mtime_ns}/{stat.st_size}/{row.get('image','')}".encode()).hexdigest()[:15]
   if prev and prev['stamp']==token and all((OUT/(prev['id']+ext)).is_file() for ext in ('.jpg','-s.jpg')):
    if 'textureLimit' in settings:prev['textureLimit']=settings['textureLimit']
    items[key]=prev;continue
   digest=hashlib.sha256(path.read_bytes()).hexdigest()
   if row and row['image']!=digest:continue
   with Image.open(path) as src:
    if src.format!='PNG' or src.width*src.height>36_000_000:continue
    im=src.convert('RGB')
   if path.stat().st_mtime_ns!=stat.st_mtime_ns:continue
   ident=digest[:24]
   save_jpeg(im,OUT/(ident+'.jpg'),94)
   kind='study' if batch=='Studies' else 'clay' if settings.get('clay') else 'render'
   item=dict(key=key,lane=lane,batch=batch,view=view,kind=kind,id=ident,stamp=token,w=im.width,h=im.height,time=row.get('stamp',int(stat.st_mtime*1000)))
   if 'textureLimit' in settings:item['textureLimit']=settings['textureLimit']
   if settings.get('spp'):item['spp']=settings['spp']
   if settings.get('lod'):item['lod']=settings['lod']
   if settings.get('neutral'):item['neutral']=True
   im.thumbnail((512,384),Image.Resampling.LANCZOS,reducing_gap=1.9)
   save_jpeg(im,OUT/(ident+'-s.jpg'),85)
   items[key]=item
  except (OSError,ValueError,Image.DecompressionBombError):continue
 result=sorted(items.values(),key=lambda v:(-v['time'],v['key']))
 if not result:raise RuntimeError('No verified review stills')
 data=encoded(result)
 atomic(OUT/'catalogue.json',data)
 atomic(OUT/'catalogue.js',b'window.galleryData('+data+b');')
 atomic(OUT/'version.txt',hashlib.sha256(data).hexdigest().encode())
 if result!=old:print('Indexed',len(result),dict(Counter(v['lane'] for v in result)),flush=True)
 return result

def label(name):return re.sub(r'(?<=[a-z])(?=[A-Z0-9])',' ',name).replace('_',' ')
def sheet(items,n,latest):
 review=ROOT/'Review'
 cursor=review/'Progress-seen.json'
 seen=set(contents(cursor,[])) if not latest else set()
 eligible=[r for r in items if r['kind']!='study']
 fresh=[r for r in eligible if r['id'] not in seen]
 if not fresh:
  print('No new Blender stills. Kept the previous sheet. Use --latest to make another.');return
 # Cycle lanes before filling with extra views. Avoid duplicate pixels across passes.
 chosen=[];ids=set();lanes=set()
 for first in [True,False]:
  for r in fresh:
   if len(chosen)==n:break
   if r['id'] in ids or (first and r['lane'] in lanes):continue
   ids.add(r['id']);lanes.add(r['lane']);chosen.append(r)
 cols=min(len(chosen),3);w=472;h=354;gap=18
 img=Image.new('RGB',(cols*(w+gap)+gap,79+((len(chosen)+cols-1)//cols)*(h+56)), '#142122')
 d=ImageDraw.Draw(img)
 def font(size):
  try:return ImageFont.truetype('DejaVuSans.ttf',size)
  except OSError:return ImageFont.load_default()
 gold='#dcc493';white='#f6f0df'
 d.text((gap,18),'GIDEON',font=font(31),fill=white)
 d.text((img.width-gap,33),'BLENDER   /   '+('LATEST' if latest or not seen else 'NEW')+'   /   '+str(len(chosen)),font=font(15),anchor='ra',fill=gold)
 for j,r in enumerate(chosen):
  x=gap+j%cols*(w+gap);y=69+j//cols*(h+56)
  with Image.open(OUT/(r['id']+'-s.jpg')) as frame:
   frame.thumbnail((w,h),Image.Resampling.LANCZOS)
   img.paste(frame,(x+(w-frame.width)//2,y+(h-frame.height)//2))
  title=label(r['view']);source=r['lane']+'  /  '+r['batch']
  def fit(text,face,width):
   if d.textlength(text,font=face)<=width:return text
   while text and d.textlength(text+'…',font=face)>width:text=text[:-1]
   return text+'…'
  title=fit(title,font(17),w*.58)
  source=fit(source,font(14),w-d.textlength(title,font=font(17))-20)
  d.text((x,y+h+9),title,font=font(17),fill=white)
  d.text((x+w,y+h+11),source,anchor='ra',font=font(14),fill=gold)
 img.save(review/'Progress.jpg',quality=91)
 if not latest:atomic(cursor,encoded(sorted({r['id'] for r in eligible})))
 print(review/'Progress.jpg',len(chosen),'of',len(fresh),'eligible stills')

if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('--sheet',action='store_true',help='write Review/Progress.jpg and advance the sheet cursor')
 parser.add_argument('--latest',action='store_true',help='make a sheet without changing its cursor')
 parser.add_argument('--count',type=int,default=9,choices=range(1,25))
 parser.add_argument('--watch',type=int,metavar='SECONDS',help='refresh while this process is running')
 args=parser.parse_args()
 data=publish()
 if args.sheet or args.latest:sheet(data,args.count,args.latest)
 while args.watch:
  time.sleep(max(5,args.watch));publish()
