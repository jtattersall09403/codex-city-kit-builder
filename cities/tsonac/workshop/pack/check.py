"""Verify a pack in place and replay the existing market route controls."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

import numpy as np

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
sys.path.insert(0,str(ROOT/'kits/arnesian'))
import stock_arnesian as stock

spec=importlib.util.spec_from_file_location('market_checks',HERE.parent/'returns/contact.py')
market=importlib.util.module_from_spec(spec)
spec.loader.exec_module(market)


def read(file):
    return json.loads(file.read_bytes())


def market_checks(atlas,model,group):
    """Reduce just one assembled exhibit to the section's original check names."""
    layout=[]
    for key,x,y,z,a,tag,*scale in model['layout']:
        if tag==group:
            xyz=[x,y,z]-np.array(stock.ORIGINS[group])
            layout.append([key,*xyz,a,tag,*scale])
    local=dict(model,layout=layout)
    result={}
    for label,level in [('near',0),('mid',1),('collision',None)]:
        batch=market.pieces(atlas,local,level)
        parts={k.removeprefix('Tso'):v for k,v in batch.items()}
        parts['ArnesianFront']=np.concatenate([parts.pop('Market'+k) for k in ('PierLeft','PierRight','Head')])
        parts['MarketShade']=parts.pop('SalesBlind' if group=='Market' else 'PrivacyBlind')
        route=market.route(parts,level is None)
        result[label]=dict(clear=route['sweeps'],controls=route['controls'],
                           headroomMm=route['headroomMm'][0],riseMm=route['maximumRiseMm'])
        # Shared stone contacts include a ray from the short pull to the sill.
        # The privacy fitting intentionally hangs past the end of that sill.
        if group=='Market':
            contact=market.contacts(parts,level is None)
            result[label]['minimumBedMm']=min(contact[k]['overlapMm'][0]
                                              for k in ('pierReturns','lintelBack','footings'))
    return result


def check(folder):
    atlas=folder/'atlas'
    report=read(folder/'report.json')
    model=read(atlas/'city.json')
    stock_keys=stock.register({})
    if set(stock_keys)!=set(model['pieces']) or model['layout']!=stock.layout(stock_keys):
        raise ValueError('Different stock or unmatched display poses')
    paths={'materialIndex':folder/'materials/index.json','projectors':folder/'soil-sources.json'}
    if report['soil']:
        paths['soil']=folder/'soil.json'
    for label,path in paths.items():
        if stock.digest(path)!=report[label]:
            raise ValueError('Changed '+label)
    if report['mapsLinked']:
        for base in set(report['materials'].values()):
            for suffix in ('','_n','_r'):
                path=folder/'materials'/(base+suffix+'.png')
                if not path.is_file() or not path.stat().st_size:
                    raise ValueError('Missing material '+path.name)
    counts=[sum(n//3 for key,*_ in model['layout'] for _,_,n in model['pieces'][key][cut])
            for cut in ('0','1')]
    for key,value in stock.audit(folder,model,counts).items():
        if value!=report[key]:
            raise ValueError('Changed '+key)
    return {group:market_checks(atlas,model,group) for group in ('Market','Privacy')}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pack',type=Path)
    args=parser.parse_args()
    print(json.dumps(check(args.pack),indent=1))
