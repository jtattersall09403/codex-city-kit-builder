"""take.py FILE: what a reader would put in its bag -> takeable.json, each with the item laid there or why it is fixed"""
import json,sys,re,glob
C='cities/show-imperial-workings/'; H=json.load(open('kits/core/furnish/held.json'))['things']; B={}
for l in open('kits/core/furnish/books.jsonl'): b=json.loads(l); B[b['id']]='book '+b['title']
S=json.load(open(C+'scenes.json'))['scenes']; view={f"{s['id']}-{i+1}.jpg":(v.get('room') or s['id'],s['id']) for s in S for i,v in enumerate(s['views'])}
yard={'drowned-prison':'prison-gate','sunken-watchtower':'tower-landing','burnt-gold-mine':'mine-yard','cut-fort':'hill-yard'}
laid={}; on={}
for f in glob.glob(C+'draft/*/*/furnish.json'):
    j=json.load(open(f)); P={t['id']:(t.get('piece') or '') for t in j['things']}; on[f.split('/')[-2]]=[(P.get(t['put'].get('on'),''),q) for t in j['things'] for q in t.get('items') or []]; laid[f.split('/')[-2]]=[q for t in j['things'] for q in t.get('items') or []]
name=lambda i:(B.get(i) or H.get(i,{}).get('name') or '').lower()
KEY=[('candle|flame','candle'),('bottle|flask','bottle|wine|ale'),('book|ledger','book'),('quill|pen','pen|quill'),('ink','ink'),('jug|ewer|pitcher|vase','ewer|jug|crock|bottle'),('plate|dish|platter','plate|dish|bowl|bread|cheese'),('bread|loaf|loaves|roll|bun','bread'),('cheese|orange|red|gourd|pumpkin|round','cheese|gourd|carrot|cabbage'),('carrot','carrot'),('cup|mug|bowl|pot|jar|crock|tin','crock|pot|bowl|ale|bottle|ink'),('basket','basket'),('bucket','bucket'),('knife|dagger|blade','dagger'),('coin','coin'),('ingot|bar|block','ingot'),('ore|gold','ore|gold'),('mushroom|fung','mushroom'),('boot|shoe','boot'),('horn','horn'),('lantern','lantern'),('hammer','hammer'),('paper|note|scroll|map|sheet','paper|note|book'),('herb|garlic|bunch|drying|dried','herb'),('meat|fish|sausage|ham|rabbit|fowl','meat|fish'),('cloth|cloak|towel|blanket','cloak|cloth')]
FIX=[('lantern|lamp','a lamp fixed to its bracket, post or rope: it lights the room'),('rope|coil|hook|chain|tongs|saw|pick|axe|spade|shovel|hammer|tool|net','hung on the wall with the working gear of the place, and part of it'),('log|firewood|wood|timber|pole|plank|stick|board','firewood or broken timber in a stack or underfoot, too big to carry'),('barrel|cask|crate|sack|chest|box|stool|chair|bench|jar|urn|jug|pot|basket','a store or a seat that stands on the floor, too big to carry; what is in it is reached through its container'),('cloth|wash|towel|blanket|sheet|linen|shirt|rag|curtain|hanging|bedroll|bedding|pillow|mat|rug|flag|banner|pennant','washing on its line, bedding or a hanging, part of the room'),('mushroom|fung|root|shelf','grows out of the post or the cave floor, taller than a hand is wide, and gives its light to the room'),('cuirass|helm|armour|mail|shield','the armour stand is one piece: the held mail in it is set by the place'),('stone|brick|rubble|ore|gold','broken rock of the fall and the vein; the ore worth taking lies loose beside it as held ore'),('seal|key|ring|shackle|iron|pan|pot|kettle','fixed ironwork of the room'),('fire|candle|flame','a flame of the room, not a thing'),('plant|leaf|lily|reed|fern|moss|flower','grows there')]
FIRST=[('pot.*(over|above|on) (the )?(fire|hearth)|kettle','the hearth\'s own pot, chained to its iron bar over the fire'),('(bucket|basket|pail|tool|stick|coil|rope|shovel|spade|pick|hammer|saw).*(hung|hanging|peg|wall|rack|under the rope)','hung on the wall with the working gear of the place, and part of it'),('iron ring|wheel','the turned iron of a wrecked cart, riveted to its frame'),('brick|rubble','broken brick of the fall'),('(ore|gold).*wall','the vein itself, fast in the rock; the ore worth taking lies loose under it'),('stacked clay|clay pots stacked|stack of (jar|pot)','a stack of storage jars, one heavy piece that stands on the floor'),('sticks in the basket|basket.*stick|sack|split log|logs|firewood','a store that stands on the floor, too big to carry'),('coil of rope|coiled rope','a haul rope for the shaft, the weight of a man, left where it was dropped')]
out=[]; done=set(); left=[]
for f in sys.argv[1:]:
    for l in open(f):
        r=json.loads(l)
        if r['picture'] not in view: continue
        w,s=view[r['picture']]
        if r.get('none'): out.append(dict(picture=r['picture'],where=w,none=True)); continue
        t=r['thing'].lower(); key=(r['picture'],t)
        if key in done: continue
        done.add(key); L=laid.get(w if w!=s else yard[s],[]); hit=None
        first=next((y for a,y in FIRST if re.search(a,t)),None)
        if first: out.append(dict(picture=r['picture'],where=w,thing=r['thing'],fixed=first)); continue
        m=re.search(r' on (?:the |top of the )?(?:near )?(barrel|desk|table|crate)',t); w_=w if w!=s else yard[s]
        if m: L=[q for p_,q in on.get(w_,[]) if m[1] in p_ or m[1]=='table' and not p_] or L
        for a,b in KEY:
            if re.search(r'\b('+a+')',t): hit=next((i for i in L if re.search(b,name(i))),None)
            if hit: break
        if re.search('armour|cuirass|helm|firewood|log|barrel|crate|sack',t): hit=None
        if hit: out.append(dict(picture=r['picture'],where=w,thing=r['thing'],item=hit)); continue
        why=next((y for a,y in FIX if re.search(r'\b('+a+')',t)),None)
        if why: out.append(dict(picture=r['picture'],where=w,thing=r['thing'],fixed=why))
        else: left.append((w,r['thing'],r['picture']))
open(C+'takeable.json','w').write('[\n'+',\n'.join(json.dumps(r,ensure_ascii=False) for r in out)+'\n]\n'); print(len(out),'rows;',len(left),'without an answer'); [print('  ',q) for q in left]
