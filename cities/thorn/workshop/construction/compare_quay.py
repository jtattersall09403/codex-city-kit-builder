"""Reproduce every native crop and paired view for the physical quay coupon."""
from pathlib import Path
import argparse,json,sys,os
repo=Path(os.environ.get('THORN_REPO',Path(__file__).resolve().parents[4])).resolve()
sys.path.insert(0,str(repo/'review'))
import correspondence
p=argparse.ArgumentParser(description=__doc__);p.add_argument('evidence',type=Path);p.add_argument('--out',type=Path,required=True)
a=p.parse_args();src=a.evidence.resolve();out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
# Crop actual subjects at native resolution. Each defect is explicit: absent
# props and whole-city skyline stay absent, even where repeatable stock exists.
assign=[
('A1','walk',[.005,.01,.33,.47],'Post, fascia and grille head','Real frame and structural brace. Study has deeper carved beam ends, foliage and square amber lattice. The canopy is cropped.',False),
('B1','aerial',[.09,.035,.48,.39],'Lapped ceramic roof and supported eave','Actual closed ceramic bed and ridge profile; simpler straight tile rolls, no elaborate round open ends, patching or planted roof.',False),
('C1','aerial',[.45,.17,.53,.41],'Joined roof run and house massing','Actual adjacent pair separated by a valley and coherent roof height. Palace terraces and rear skyline absent from this sample.',False),
('D1','bank',[.44,.01,.55,.42],'Quay lifting crane and distant skyline','Actual guard and timber roof at planned side; crane, rigging sweep, ship and distant towers absent.',True),
('A2','walk',[.01,.32,.37,.57],'Stone post foot and wooden grille','Actual stone collar with green stained masonry and two horizontal bars. Study deeper aged individual blocks, pegs, mouldings and amber lattice; base too small and regular.',False),
('B2','court',[.01,.18,.56,.70],'Cargo doorway and actual interior arrival','Actual cargo bore through the timber wall and unobstructed threshold indoors. Native leaves, cargo, hanging lamp, deeper hardware and working interior not present.',False),
('C2','join',[.32,.10,.61,.70],'Door, posts and frontage rhythm','Actual lintel and doorway alternating grille bays. Reference full door, amber glazing, moulded fascia, rope fittings, flower pots, trade goods and shaded recesses remain unresolved.',False),
('D2','bank',[.35,.21,.64,.40],'Rail structure and post collars','Actual continued handrail and wrapped iron straps at physical deck edge. Study richer curved timber ends and bound fitting; working crane and loading cargo absent.',False),
('A3','join',[.01,.58,.48,.41],'Wood plank tread and threshold edge','Continuous boards and staggered joints. Study stronger isolated broken board repairs, varied end-grain and damp grime in seams; our grain repetitive.',False),
('B3','walk',[.23,.59,.73,.40],'Clear working deck and worn grain','Large walkable deck has measured actual seams and joints. Reference richer localized patch repairs and blended wet wear; actual grain too uniform.',False),
('C3','bank',[.05,.43,.68,.31],'Deck edge, joist depth and bracket','Actual platform end grain, beam and physically seated braces. Study varied fascia scars, hewn joist ends and peg fastenings; actual ends boxy.',False),
('D3','bank',[.14,.55,.70,.44],'Driven posts and dry-bank stone heads','Actual fitted tiered masonry foot and diagonal timber braces carried to surveyed bed. Reference rough varied masonry, algae, wet strand and puddling; replay earth lacks surface water/material detail.',False),
]
for stage in ('near','grey'):
    matches={c:dict(image=str(src/f'{cam}-{stage}.jpg'),rect=rect,feature=feat,note=note,defects=[note],missing=missing) for c,cam,rect,feat,note,missing in assign}
    path=out/f'matches-{stage}.json';path.write_text(json.dumps(matches,indent=2)+'\n')
    r=correspondence.run(src/'study.png',path,out/f'compare-{stage}');print(r['counts']);correspondence.verify(out/f'compare-{stage}')
