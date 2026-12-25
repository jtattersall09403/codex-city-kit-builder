"""Reproduce 12 feature comparisons per pass from retained full originals."""
from pathlib import Path
import argparse,json,sys,os
repo=Path(os.environ.get('THORN_REPO',Path(__file__).resolve().parents[4])).resolve()
sys.path.insert(0,str(repo/'review'))
import correspondence
p=argparse.ArgumentParser(description=__doc__);p.add_argument('evidence',type=Path);p.add_argument('--out',type=Path,required=True)
a=p.parse_args();src=a.evidence.resolve();out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
study=src/'study.png'
# Each cell points to an actual feature, held-back site context or explicit
# scope gap. Reference generated stone steps are not present in plan: flat joint measured.
assign=[
('A1','reverse',[.015,.015,.31,.36],'Door top and post/woven infill','Real opening, timber lintel and wicker. Study richer worn end-grain and brace pegs.'),
('B1','shore',[.27,.03,.32,.37],'Window, brace, eave','Actual discrete grille and raking eave brace. Reference heavier carved crosscut, tighter sheaf ends.'),
('C1','shore',[.04,.02,.34,.34],'Joined frontage eaves','Actual dense run and repeated frames; near frayed roof, coarse binding.'),
('D1','northern',[.24,.04,.52,.40],'Distant run and skyline','Actual repeated roof and house front continue to guard turn; distant palace, merchants and sails excluded from detached proof.'),
('A2','reverse',[.02,.36,.33,.62],'Open doorway and landing','Actual bore, support floor and open room fixture. Study has furnishing, proper wood threshold; ours inherited stone threshold and open unapproved interior.'),
('B2','northern',[.015,.48,.39,.47],'Window sill and frontage base','Actual grilles and continuous wall plinth. Study more pronounced woven relief, worn fibres and weather marks.'),
('C2','reverse',[.27,.46,.42,.50],'Wall foot and clear joined boardwalk','Actual continuous reed frontage foot and plank field with railing shadow. Study finer wall plinth wear and wood grain; actual threshold bright stone.'),
('D2','reverse',[.66,.50,.33,.46],'Continuous rails and near post','Actual joined handrail and posts doubled at module joints. Mid collar most disappears, near rope decorative around mortised rails. Reference functionally bound, richer fibre and shore context.'),
('A3','entry',[.02,.51,.42,.46],'Basalt shore approach and parapet','Actual level gate parapet; reference carved block, steps and wet staining. Plan maintains grade 2.4m; steps intentionally absent, carving/dirt unresolved.'),
('B3','entry',[.30,.43,.48,.38],'Stone-to-wood transition','Actual level material boundary; no gap after native correction. Reference steps and richer puddling; no abrupt riser in approved plan.'),
('C3','southbank',[.64,.58,.35,.39],'Deck strata and corner bearing','Actual plank edge, sill and guard pile contact; near and mid physical layers and seams. Reference peg and end-grain detail stronger; stone transition compared in B3.'),
('D3','bank',[.55,.48,.43,.50],'Pile, braces and water-side bearing','Actual driven posts, stringers and braces to replay bed. Analytic sea without actual ripples, wet strand or dressing.'),
]
for stage in ('near','grey'):
    matches={c:dict(image=str(src/f'{cam}-{stage}.jpg'),rect=rect,feature=feat,note=note,defects=[note.split('. ')[-1]],missing=False) for c,cam,rect,feat,note in assign}
    path=out/f'matches-{stage}.json';path.write_text(json.dumps(matches,indent=2)+'\n')
    r=correspondence.run(study,path,out/f'compare-{stage}');print(r['counts']);correspondence.verify(out/f'compare-{stage}')
