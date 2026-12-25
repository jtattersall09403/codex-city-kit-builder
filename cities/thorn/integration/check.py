"""Validate the Thorn native obligation register against current design sources.

Read-only. Optional --game points to the actual Skyrim Argonia checkout and
also compares the exact current service source rows. This check establishes
traceability/coverage only, never placement, asset selection or runtime.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

CITY = Path(__file__).resolve().parents[1]
HERE = CITY / 'integration'


def need(ok, why):
    if not ok:
        raise ValueError(why)


def read(path):
    return json.loads(path.read_text())


def unique(rows, fields):
    keys = [tuple(r[k] for k in fields) for r in rows]
    need(len(keys) == len(set(keys)), f'duplicate {fields}')
    return {key:r for key,r in zip(keys,rows)}


def check(doc, city=CITY, game=None):
    need(doc['schema'] == 1 and re.fullmatch('[0-9a-f]{40}',doc['gameMain']), 'unknown schema/main revision')
    root = 'https://github.com/jtattersall09403/skyrim-argonia/blob/' + doc['gameMain'] + '/'
    sources=doc['authoritySources']
    for key,url in sources.items():
        need(url.startswith(root) or (url.startswith('../') and (city/'integration'/url).resolve().is_file()),
             f'{key}: missing or unpinned authority source')
    auth = read(city/'authority/assignments.json')
    district = read(city/'blocks/district.json')
    hist = read(city/'fit_trial/requirements.json')
    a={r['id']:r for r in auth['records']}
    sites={'thorn','fort-thornmoth'}
    roles={r['role'] for r in district['plots'].values()}
    refs={k[0]:r for k,r in unique(doc['references'],('id',)).items()}
    sources_used=set()
    for key,r in refs.items():
        need(r['site'] in sites and r['target']['host'] in (roles|set(a)|set(district['spaces'])),f'{key}: unknown site/host')
        q=r['quantity']
        need((type(q) is int and q>0) or (q is None and r['quantityScope']=='contents count unresolved'),f'{key}: invalid quantity')
        host=r['target']['host']
        if host in a:
            need(a[host]['site']==r['site'],f'{key}: host belongs to another site')
            need(a[host]['owner'] in (None,r['ownerAuthority']),f'{key}: departed from authorised owner')
        if r['target']['kind']=='plot':need(host in roles,f'{key}: missing plot role')
        if r['target']['kind']=='outdoor-space':need(host in district['spaces'],f'{key}: missing outdoor space')
        if r['target']['kind']=='fort-block':need(host in a and a[host]['site']=='fort-thornmoth',f'{key}: missing fort block')
        need(r['evidence'] and set(r['evidence'])<=set(sources),f'{key}: missing evidence')
        sources_used.update(r['evidence'])
        need(r['requiredFields']==r['use'] and r['use'] in doc['requiredByUse'] and doc['requiredByUse'][r['use']],f'{key}: missing use-specific validation contract')
        # Current register is an *unbound requirements* artifact. The source
        # hints in known are not verified winning bases, owner or placed refs.
        need(r['binding']==dict(status='unresolved',base=None,placedRef=None,ownerForm=None,winningDigest=None,registeredPose=None),f'{key}: unproved native binding')
        need(r['runtime']=='outstanding' and r['geometry']=='final refit outstanding',f'{key}: unproved completion')
        if 'historicReserve' in r:
            legacy=r['historicReserve'];room=r['target']['roomHint']
            need(room in hist['rooms'] and any(s['role']==legacy for s in hist['rooms'][room]['slots']) and not legacy.endswith(' access'),f'{key}: stale/approach-only historical reserve')
        expected_kind={'open':'CONT','sit':'FURN','sleep':'FURN','craft':'FURN','door':'DOOR','harvest':'FLOR',
                       'activate':'ACTI','actor':'NPC_','marker':'REFR-marker','motion':'UNRESOLVED'}
        if r['use'] in expected_kind:need(r['kind']==expected_kind[r['use']],f'{key}: mismatched required record signature')
    legacy_pairs=[(r['target']['roomHint'],r['historicReserve']) for r in refs.values() if 'historicReserve' in r]
    need(len(legacy_pairs)==len(set(legacy_pairs)),'same historical reserve counted twice')
    hints=unique(doc['historicalInspectionHints'],('roomHint','role'))
    for (room,role),hint in hints.items():
        need(room in hist['rooms'] and any(s['role']==role for s in hist['rooms'][room]['slots']) and hint['reason'],f'{room}/{role}: stale inspection hint')
        need((room,role) not in legacy_pairs,f'{room}/{role}: already counted as proposed native reference')
    need(len(doc['requiredCommonFields'])==len(set(doc['requiredCommonFields'])) and len(doc['requiredCommonFields'])>=9,'incomplete common validation contract')

    # All service rows must match the sanctioned assignment(s), with each
    # requirement in the right site, and no duplicated or missing seq.
    specs={}
    for host,r in a.items():
        for s in r['services']:
            k=(r['site'],s['seq'])
            need(k not in specs,f'duplicate service authority {k}')
            specs[k]=dict(s,host=host)
    services=unique(doc['services'],('place_id','seq'))
    need(set(services)==set(specs),'authoritative service coverage mismatch')
    need({(p,n) for p,N in [('thorn',21),('fort-thornmoth',6)] for n in range(N)}==set(services),'unexpected service count or sequence')
    for k,s in services.items():
        want=specs[k]
        need(s['give_kind_id']==want['give_kind_id'] and s['count']==want['count'] and s['detail'],f'{k}: changed service requirement')
        ids=s['requirements']
        need(ids and len(set(ids))==len(ids) and all(i in refs and refs[i]['site']==k[0] for i in ids),f'{k}: missing, duplicate or wrong-site service fixture')
        need(any(refs[i]['target']['host']==want['host'] for i in ids),f'{k}: service host differs from authority assignment')
        need(s['authority'].startswith(root+'newworld/story/data/db/place_give.jsonl#L') and s['runtime']=='outstanding',f'{k}: authority or runtime state')
    harvest=services['thorn',20]['requirements']
    need(len(harvest)==6 and all(refs[k]['kind']=='FLOR' and refs[k]['quantity']==1 and refs[k]['known'].get('ingredient')=='saltrice' for k in harvest),'saltrice harvests not individually represented')
    if game is not None:
        actual=[]
        for n,line in enumerate((game/'newworld/story/data/db/place_give.jsonl').read_text().splitlines(),1):
            row=json.loads(line)
            if row['place_id'] in sites:actual.append((n,row))
        need(len(actual)==27,'actual service source coverage changed')
        for n,row in actual:
            r=services[(row['place_id'],row['seq'])]
            need({k:r[k] for k in row} == row and r['authority'].endswith(f'#L{n}'),'game source changed; re-review exact service rows')

    # Required native references and exact quest semantics. The two Ulvarys
    # container IDs derive from the authored existing manifest's stable names.
    manifest=read(city/'items.json');room='HomeThorn_Ulvarys'
    gold='Skyrim.esm:00000F'
    for id,item,asset in [('thorn.ulvarys-letters','letters','correspondence'),('thorn.ulvarys-gold','gold','cash')]:
        r=refs[id];t=next(t for t in manifest['spaces'][room]['things'] if t['id']==item)
        stable='LAY'+hashlib.sha1(f'{room}#kit-thorn-{room}/{item}'.encode()).hexdigest()[:10].upper()+'PLACE'
        need(t['asset']==asset and t['front']=='-y' and manifest['assets'][asset]['type']=='CONT' and t['owner']=='House Ulvarys','changed Ulvarys authored manifest')
        need(r['target']['roomHint']==room and r['kind']=='CONT' and r['ownerAuthority']=='House Ulvarys' and r['known']['stagedStableId']==stable and r['known']['manifestId']==item and r['known']['front']==t['front'] and r['known']['reset']=='never','changed Ulvarys native obligation')
        need(r['known']['containerLock'].startswith('unresolved'), 'container lock invented from outer door')
    need(refs['thorn.ulvarys-gold']['known']['contents']=={gold:400},'wrong exact Ulvarys reward')
    need(refs['thorn.ulvarys-door']['known']['lockSchedule']=={'day':'open','night':'Expert'},'wrong Ulvarys outer door schedule')
    disclosures=refs['thorn.ulvarys-letters']['known']['disclosures']
    need(len(disclosures)==3 and all(any(w in r for r in disclosures) for w in ('Llaros','Redclay Watch','Julo','Speaks-at-the-Falls')),'missing letter disclosures')
    need(refs['thorn.cardruhn-stall-cash']['known']['conditionalReward']['With Ervyn']=={gold:2000} and 'closes' in refs['thorn.cardruhn-stall-cash']['known']['conditionalReward']['With Dalvela'],'wrong Cardruhn outcomes')
    need(refs['thorn.queen-door']['known']['lock']=='Master' and 'Ervyn' in refs['thorn.queen-door']['known']['keyHolder'],'missing quest ship access policy')
    need(refs['thorn.seloth-door']['known']['lanternCount']==2 and refs['thorn.seloth-bed']['use']=='sleep' and refs['thorn.seloth-chest']['kind']=='CONT','missing safehouse obligations')
    need(refs['thorn.saint-roris']['known']['effect']=='Cure Disease; Resist Disease 8 h','wrong Saint Roris effect')
    # Native and foreign law use different owner and target systems.
    need(doc['siteRules']['thorn']['law']=='native' and doc['siteRules']['thorn']['noPrisonCell'] and doc['siteRules']['thorn']['noPlayerInventoryChest'] and doc['siteRules']['fort-thornmoth']['law']=='foreign','mixed site law')
    for id,site,crime,base in [('thorn.owing-stolen','thorn','STOL','Skyrim.esm:0267E7'),('fort.evidence-stolen','fort-thornmoth','STOL','Skyrim.esm:0267E7'),('fort.evidence-inventory','fort-thornmoth','PLCN','Skyrim.esm:108D36')]:
        r=refs[id];k=r['known']
        need(r['site']==site and r['kind']=='CONT' and r['ownerAuthority']==site+'.crime (symbolic game owner)' and k['crimeRole']==crime and k['sourceBaseHint']==base and k['contents']=={} and k['reset'].startswith('never') and k['persistent'] is True,f'{id}: changed native evidence obligations')
    need(not any(r['site']=='thorn' and (r['known'].get('crimeRole')=='PLCN' or 'prison-bed' in r['id']) for r in refs.values()),'foreign imprisonment substituted into Thorn')
    need(set(doc['siteRules']['fort-thornmoth']['guardJailFor'])=={'fort-thornmoth','outpost-23-m64','outpost-29-m66'},'foreign jail jurisdiction omitted')
    need(refs['fort.release-marker']['known']['paired']=='fort.prison-marker' and refs['fort.prison-marker']['known']['paired']=='fort.release-marker','foreign jail marker pairing broken')
    need(refs['fort.guest-bunk']['target']['host']=='MothBarracks' and set(services['fort-thornmoth',4]['requirements'])=={'fort.guest-bunk'} and len([r for r in refs if r.startswith('fort.watch-bunk.')])==8,'guest and resident bunk programme lost')
    need(refs['fort.contraband-door']['known']['lock'].startswith('locked;') and refs['fort.confiscated-goods']['known']['exactCounts'] is None and refs['fort.confiscated-goods']['quantity'] is None,'unproved confiscated inventory or lock')
    need({r for r in refs if r.startswith('fort.cell-gate.')}=={'fort.cell-gate.west','fort.cell-gate.east'},'separate cell gate programme lost')

    # Every current district role and fort block has explicit portal
    # reconciliation, including new ones without a historical room.
    portals=unique(doc['portals'],('site','host'))
    expected={(a.get(h,{}).get('site','thorn'),h) for h in roles}|{('fort-thornmoth',k) for k,v in a.items() if v['site']=='fort-thornmoth' and v['kind']=='building'}
    need(set(portals)==expected,'plot/fort portal coverage stale')
    for (site,host),r in portals.items():
        need(set(r['plotParts'])=={k for k,p in district['plots'].items() if p['role']==host} and r['nativePairs'] is None and r['runtime']=='outstanding',f'{host}: stale plot members or unproved portal')
        room='HomeThorn_'+host
        need(r['intendedRoom']==(room if room in hist['rooms'] else None),f'{host}: stale room hint')
        need(all(k in refs and refs[k]['target']['host']==host and refs[k]['use']=='door' for k in r['specialDoorRefs']),f'{host}: inconsistent special door')
    # Read actual handoff data, preserve trial (not final placement) boundary.
    f=read(city/'research/Physical/L1-01/Indoor/DresCounter/handoff.json')
    measured=unique(doc['measuredFixedSurfaces'],('host',))
    need(set(measured)=={(k,) for k in f},'measured fixed support coverage changed')
    for (host,),r in measured.items():
        h=f[host]
        need(r['geometry']=='STAT' and r['fixture']==h['id'] and r['surface']==h['surface']['id'] and r['sourceAtlas']==h['sourceAtlas'] and r['poseTrial']==h['pose'] and r['actualForm']==h['actualForm'] and r['ownerForm']==h['ownerForm'] and r['actualForm'] is None,'fixed handoff stale or promoted to native')
    return {'serviceRows':len(services),'obligationRows':len(refs),'storyAndServiceRows':sum(r['quantityScope'] in ('required','contents count unresolved') for r in refs.values()),'bySite':dict(Counter(r['site'] for r in refs.values())),
            'byQuantityScope':dict(Counter(r['quantityScope'] for r in refs.values())), 'portalHosts':len(portals),
            'historicalInspectionHints':len(doc['historicalInspectionHints']),'measuredFixedSupports':len(measured),
            'nativeBindings':0,'runtimeVerified':0,'gameServiceRowsCompared':game is not None}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--city',type=Path,default=CITY);p.add_argument('--game',type=Path)
    a=p.parse_args()
    try:print(json.dumps(check(read(a.city/'integration/native-inventory.json'),a.city,a.game),indent=2))
    except (ValueError,KeyError,TypeError,OSError,StopIteration) as e:p.error(str(e))


if __name__=='__main__':main()
