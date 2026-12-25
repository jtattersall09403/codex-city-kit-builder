"""Reproduce the twelve native correspondence pairs from retained originals."""
from pathlib import Path
import argparse,json,sys,os
repo=Path(os.environ.get("THORN_REPO",Path(__file__).resolve().parents[4])).resolve()
sys.path.insert(0,str(repo/'review'))
import correspondence
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("evidence",type=Path)
parser.add_argument("--out",type=Path,required=True)
args=parser.parse_args()
source=args.evidence.resolve();out=args.out.resolve();out.mkdir(parents=True,exist_ok=True)
study=source/'study.png' 
# Normalized rectangles selected on actual near images; retain identical
# rect/camera for grey comparison. Every study cell has explicit mapping.
assign=[
('A1','walk',[.04,.38,.38,.46],'Guard posts, two rails and rope','Guard carries both rail heights; rope stands on post at near cut, thinner profile in mid. Study round rail; ours hewn rectangular beam.'),
('B1','bank',[.25,.11,.34,.33],'Woven screen, window and guard','Actual inherited coarse wicker and discrete grille members; finer weave and rail wear in study.'),
('C1','bank',[.27,.22,.20,.29],'Corner post lashing and sill','Actual two bands on driven guard; study post coincides with corner dwelling, ours guard at outer edge.'),
('D1','water',[.58,.02,.39,.41],'East wall window and lower plate','Inherited window and plate preserve clear silhouettes; less crossgrain surface relief, no distant city in detached fixture.'),
('A2','bank',[.05,.44,.24,.32],'Transverse header, pile and braces','Actual stacked beam, angled brace and deep pile. Study shows more rotated natural beam edges and peg ends.'),
('B2','bank',[.25,.40,.30,.34],'Sill and brace bearing','Actual solid sill/header layers and bracing; wider cap scarf and more individual timber texture in study.'),
('C2','water',[.43,.41,.30,.39],'Pile-to-joist and peg join','Actual pile top intersects girder; bolts/peg ends fewer, timber crosscuts need more broken weathered edges.'),
('D2','water',[.70,.43,.28,.40],'Water-facing structural bracing','Three visible rear piles and diagonal braces to supported timber. Study detail denser, camera background unresolved.'),
('A3','bank',[.015,.66,.32,.33],'Exposed shoreline and pile feet','Replay grid proves bed intersection; mud has less micro-relief and wet detail. No detached shore dressing.'),
('B3','contact',[.08,.49,.47,.5],'Near pile foot through wet silt','Continuous grain without green collar; mud grade touches actual pile, study roots are intentionally omitted for driven timber.'),
('C3','water',[.47,.66,.32,.32],'Waterline silhouette and pile foot','Actual analytic water plane and soil absorption. Study has wet sheen and roots; real runtime water not checked.'),
('D3','water',[.74,.66,.25,.33],'Shallow water and adjacent pile feet','Adjacent pile foot in analytic sea. Native diagonals and exact tide need pinned game sample.')]
for pass_ in ('near','grey'):
    matches={cell:{'image':str(source/f'Canal17-{cam}-{pass_}.jpg'),'rect':rec,
                   'feature':feature,'note':note,'defects':[note.split('. ')[-1]],
                   'missing':False} for cell,cam,rec,feature,note in assign}
    path=out/f'matches-{pass_}.json';path.write_text(json.dumps(matches,indent=2)+'\n')
    result=correspondence.run(study,path,out/f'compare-{pass_}')
    print(pass_,result['counts']);correspondence.verify(out/f'compare-{pass_}')
