"""Render an explicit L1 cultural-family coverage inventory from the revised plan.

No scores, no inferred runtime verification; the matrix tracks unresolved work
under existing L1-01 acceptance rather than creating or averaging grades.
"""
import json, hashlib
from pathlib import Path
from collections import defaultdict

CITY=Path('cities/thorn')
P=CITY/'blocks/district.json'

FAMILIES={
 'velothi':('Shrine shaft/crown and shrine-side room',[
  ('Current measured trial','research/Physical/velothi/gilt/README.md'),
  ('Carved flank trial','research/Physical/velothi/flank/README.md'),
  ('Earlier room view','research/Physical/L1-01/Indoor/HomeThorn_SaintRoris/Service-0.jpg')],
  'Carved flank relief, actually metal-readable dome, sufficiently occupied shrine room, altar and memorial fixed furnishings; actual installed grade and sky composition.'),
 'imperial':('Old keep, Nine, toll and forge',[
  ('Current town Old Keep trial','research/Physical/old-keep/review.md'),
  ('Fort physical analogue','research/Physical/fort-stock/README.md'),
  ('Historical Old Keep room view','research/Physical/L1-01/Indoor/OldKeep/Entry-0.jpg')],
  'Re-review distinct town Imperial street composition, old keep craft hall and forge; verify true functional work stations, native door and heraldry; retain separate fort proof.'),
 'tile':('Crossed gable, swept tile and connected commercial shell',[
  ('Current combined court','research/Physical/merchant/combined-mid/README.md'),
  ('Historical safe-house room','research/Physical/L1-01/Indoor/TwoLanterns/Work-0.jpg')],
  'Actual distance transition, alternate roof join and usable interiors for merchant, Ulvarys and Two Lanterns. Actual grade, skylines and service/quest identities.'),
 'civic':('Dres/Velothi and carved Tsonac civic stock',[
  ('Palace refinement','research/Physical/palace/tier-detail/README.md'),
  ('Cistern and handoff','research/Physical/merchant/overflow-export/REPORT.md'),
  ('Planted market stele','research/Physical/merchant/stele/README.md'),
  ('Barsaebic foundation','research/Physical/barsaebic/README.md'),
  ('Historical palace interior view','research/Physical/L1-01/Indoor/ThornPalace/Entry-0.jpg')],
  'Occupied palace tiers and two pylons in actual design, carved market hall, stonework detail and actual water, shrine skyline, fixed palace and public room furnishing.'),
 'dres':('Battered masonry, ashlar openings and household/interior stock',[
  ('Current joined market','research/Physical/merchant/combined/README.md'),
  ('Interior reveals','research/Physical/L1-01/Indoor/DresReveals/README.md'),
  ('Fixed reading and ledger trial','research/Physical/L1-01/Indoor/DresCounter/README.md'),
  ('Three independent shelf boards','research/Physical/L1-01/Indoor/DresLedgerShelf/README.md'),
  ('Compact shelf, matched views and new defect','research/Physical/L1-01/Indoor/DresLedgerShelf/compact/README.md'),
  ('New cultural identity acceptance','CULTURAL-IDENTITY.md')],
  'Develop distinctly Dres structural sections, vaults, battered shoulders, doors and floor finish. Fix measured shelf inlay contact; refine inlaid and worn surfaces, validate other room/house sizes and stairs, support surfaces and native functional reserve contract; actual occupied terrace backs and service space.'),
 'timber':('Raised wet-quarter work and domestic timber',[
  ('Historical shell/joint trial','research/Physical/L1-02/loading.md'),
  ('Current quay fit and native needs','research/Physical/quay-planning/PLAN.md'),
  ('Joined dry-bank quay prototype','research/Physical/quay/README.md'),
  ('Historical indoor safe house','research/Physical/L1-01/Indoor/TwoLanterns/Work-0.jpg')],
  'Complete joined raised quay after verified bearing and seams, mid yard paving, covered entrance and repeat visual tests; real grade and supporting footing; warehouses, tavern, stealth patrol and paired iron lantern roles; re-review stock and native bindings.'),
 'reed':('Reed housing and wet-ground thresholds',[
  ('Current fitted piling','research/Physical/reed-stilt/README.md'),
  ('Joined reed-bank row','research/Physical/stilt-join/README.md'),
  ('Historical waterfront view','research/Physical/L3-01/port/Weir-1.jpg')],
  'Fresh reed/stilt study, actual alternative held-back geometry, slope and water contact, roof weathering, fixed furnishing, exact domestic access.'),
}
OTHER=[
 ('Barsaebic foundations and historical fragments','Evidence dossier and earlier physical samples','evidence.md',
  'Fresh cut stone/overbuilt abutment study, prove retained fabric and new masonry bearing; do not invent a canonical ruin.'),
 ('Fort Thornmoth: independent Imperial hilltop and service spaces','Current distinct farther cut and packing','research/Physical/fort-stock/world-lod-far/README.md',
  'Installed world cuts and gate piers, hoarding, separate active bar reference, real hill support, yard/rooms, approach and native tests.'),
 ('Saltrice fields and irrigated network','Current grade-adapted crossing stock','research/Physical/fields-crossing/grade/README.md',
  'Actual rice mixed material proof: fields-crossing/rice-mixed23/REPORT.md. Improve crop shape and distance; installed terrain and wet mouth connection, lower collector and six native harvests remain.'),
 ('Roads, retaining walls, quays, bridges and designed public spaces','Current plan','blocks/README.md',
  'Physical paired grey/finish study per distinct route and grade; bearing, clear way, actual drainage, all authored outdoor space boundaries and focus.'),
]

def main(out):
    raw=P.read_bytes(); plan=json.loads(raw);by=defaultdict(list)
    for name,plot in plan['plots'].items():by[plot['style']].append(name)
    assert set(by)==set(FAMILIES)
    entries=[]
    md=['# Cultural stock coverage under L1-01','',
        '21 December 2026, derived from the owner-approved revised district. The [owner’s regional identity and acceptance requirements](../../CULTURAL-IDENTITY.md) add distinct structure and interiors to every family. This inventory identifies all plot families and representative proof available so far. It is **not an acceptance review**. No grade is inferred from partial or historical evidence. The task remains L1-01 until every family meets its current scope; other L1 objectives remain independent. Site integration stays at Level 3.','',
        f'Current plan SHA-256: `{hashlib.sha256(raw).hexdigest()}`. {len(plan["plots"])} plot envelopes. Previous compact site not counted.','',
        '| Physical family | Planned envelopes | Evidence available | Outstanding physical work |','| --- | ---: | --- | --- |']
    def href(path):
        assert (CITY/path).is_file(),path
        return '../../'+path
    for style, (label,evidence,gap) in FAMILIES.items():
        rows=sorted(by[style])
        links='; '.join(f'[{name}]({href(path)})' for name,path in evidence)
        md.append(f'| {label} ({style}) | {len(rows)} | {links} | {gap} |')
        entries.append(dict(style=style,plotNames=rows,evidence=[path for _,path in evidence],open=gap,grade=None))
    md+=['','## Other site-scale families to review in physical isolation','']
    for label,desc,path,gap in OTHER:
        md.append(f'- **{label}** — [{desc}]({href(path)}). {gap}')
    md+=['','## Assigned plan envelopes by family','']
    for r in entries:md.append(f'- **{r["style"]}**: '+', '.join(r['plotNames']))
    md+=['','Historical and revised receipt status must remain explicit. Reproduce existing stock at the same scale and material before using past proof; fold later physical fixes back through already tested representative variants. Do not grant an averaged grade.']
    out.mkdir(parents=True,exist_ok=True);(out/'README.md').write_text('\n'.join(md)+'\n')
    (out/'families.json').write_text(json.dumps(dict(planSha=hashlib.sha256(raw).hexdigest(),families=entries,other=[dict(label=a,evidence=c,open=d,grade=None) for a,b,c,d in OTHER]),indent=2)+'\n')

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);main(p.parse_args().out)
