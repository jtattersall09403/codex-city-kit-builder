"""Read-only construction diagnostics from a stock_inventory.py database.

python src/stock_audit.py Review/stock.db --profile game --lod 0
python src/stock_audit.py Review/stock.db --profile source --family 24_HEX_DIGITS
python src/stock_audit.py Review/stock.db --scope Exterior --ordinal 310
python src/stock_audit.py Review/stock.db --detail MATERIAL_REGISTER_ID

A stock occurrence belongs to one authored helper or Fabric operation. An
unassigned facet is one polygon, never one component. Raw surfaces bypass the
helper path. Counts are from the last database snapshot. No approval is made.
"""
import argparse
import json
from pathlib import Path
import sqlite3


def rows(db,query,*args):
    cursor=db.execute(query,args)
    keys=[s[0] for s in cursor.description]
    return [dict(zip(keys,row)) for row in cursor]


def report(db,profile,lod,limit=12):
    def select(sql):
        return rows(db,sql,profile,lod,*([limit] if 'LIMIT ?' in sql else []))
    # Each carrier is unique within a scope. Aggregate events before joining
    # copies to avoid accidental cross products with materials or caller sites.
    # Databases from earlier readers have no raw provenance. Leave it open.
    rawTable='raw_sources' if db.execute(
        "SELECT 1 FROM sqlite_master WHERE name='raw_sources'").fetchone() else (
        "(SELECT NULL job,NULL material,NULL operator,NULL generator,NULL triangles WHERE 0)")
    coverage=select(f"""
        WITH counts AS (
            SELECT o.job,
                SUM(CASE WHEN f.kind='facet' THEN o.occurrences ELSE 0 END) facets,
                SUM(CASE WHEN f.kind!='facet' THEN o.occurrences ELSE 0 END) operations
            FROM operations o JOIN families f ON f.id=o.family GROUP BY o.job
        ), parts AS (
            SELECT c.*,coalesce(n.operations,0) ops,coalesce(n.facets,0) facets,
                   coalesce((SELECT sum(value) FROM json_each(c.raw)),0) rawTriangles,
                   coalesce((SELECT sum(triangles) FROM {rawTable} src WHERE src.job=c.job),0) namedRaw
            FROM coverage c LEFT JOIN counts n USING(job)
            WHERE c.profile=? AND c.lod=?
        )
        SELECT zone,SUM(copies) placements,COUNT(DISTINCT piece) pieces,
           SUM(CASE WHEN state NOT IN ('pending','error') THEN copies ELSE 0 END) traced,
           SUM(CASE WHEN state='matched' THEN copies ELSE 0 END) replayMatched,
           SUM(CASE WHEN state='different' THEN copies ELSE 0 END) replayDifferent,
           SUM(CASE WHEN triangles=0 THEN copies ELSE 0 END) emptyInAtlas,
           SUM(CASE WHEN ops>0 THEN copies ELSE 0 END) withStock,
           SUM(CASE WHEN (ops>0 OR rawTriangles>0) AND facets=0 AND rawTriangles=namedRaw THEN copies ELSE 0 END) fullyAssigned,
           SUM(CASE WHEN rawTriangles>0 THEN copies ELSE 0 END) withRaw,
           SUM(CASE WHEN facets>0 THEN copies ELSE 0 END) withFacets,
           SUM(copies*ops) operations, SUM(copies*facets) unassignedFacets,
           SUM(copies*rawTriangles) rawTriangles,
           SUM(copies*namedRaw) attributedRawTriangles,
           SUM(copies*(rawTriangles-namedRaw)) unknownRawTriangles
        FROM parts GROUP BY zone ORDER BY zone""")
    if not coverage:
        raise ValueError('No such profile in the snapshot')
    return dict(profile=profile,lod=lod,
        recipe=db.execute("SELECT value FROM meta WHERE id='recipe'").fetchone()[0],
        coverage=coverage,
        totals=select("""SELECT count(*) families,coalesce(sum(placed),0) operations,
                           coalesce(sum(bound),0) onMatchedMeshes
                         FROM ranked_stock WHERE profile=? AND lod=?""")[0],
        topFamilies=select("""SELECT * FROM ranked_stock WHERE profile=? AND lod=?
                              ORDER BY placed DESC,id LIMIT ?"""),
        unassigned=select("""
            SELECT zone,src.key generator,SUM(s.copies*src.value) facets,
                   COUNT(DISTINCT s.piece) pieces,MIN(s.piece) example
            FROM placed_stock s JOIN json_each(s.generators) src
            WHERE profile=? AND lod=? AND s.kind='facet'
            GROUP BY zone,src.key ORDER BY facets DESC,zone,generator LIMIT ?"""),
        raw=select(f"""
            SELECT zone,g.key material,src.operator,src.generator,SUM(c.copies*g.value) triangles,
                   COUNT(DISTINCT c.piece) pieces,MIN(c.piece) example
            FROM coverage c JOIN json_each(c.raw) g
            LEFT JOIN {rawTable} src ON src.job=c.job AND src.material=g.key
            WHERE profile=? AND lod=?
            GROUP BY zone,g.key,src.operator,src.generator ORDER BY triangles DESC,zone,material LIMIT ?"""),
        differences=select("""
            SELECT zone,piece,SUM(copies) placements,triangles,generatedTriangles
            FROM coverage WHERE profile=? AND lod=? AND state='different'
            GROUP BY zone,piece,triangles,generatedTriangles
            ORDER BY placements DESC,zone,piece LIMIT ?"""),
        errors=select("""SELECT DISTINCT zone,piece,error FROM coverage
                         WHERE profile=? AND lod=? AND state='error'
                         ORDER BY zone,piece"""))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('db',type=Path)
    parser.add_argument('--profile',choices=('source','game'),default='source')
    parser.add_argument('--lod',choices=(0,1),type=int,default=0)
    parser.add_argument('--limit',type=int,default=12)
    select=parser.add_mutually_exclusive_group()
    select.add_argument('--family')
    select.add_argument('--scope')
    select.add_argument('--detail')
    parser.add_argument('--ordinal',type=int)
    args=parser.parse_args()
    if (args.scope is None)!=(args.ordinal is None) or args.limit<1:
        parser.error('Use --scope with --ordinal and a positive --limit')
    db=sqlite3.connect(args.db.resolve().as_uri()+'?mode=ro',uri=True)
    if args.family:
        result=rows(db,"""SELECT * FROM stock_placements
                         WHERE profile=? AND lod=? AND id=? ORDER BY scope,ordinal""",
                    args.profile,args.lod,args.family)
    elif args.detail:
        result=rows(db,"""SELECT * FROM material_candidates
                         WHERE profile=? AND lod=? AND detail=?
                         ORDER BY scope,piece,scale,family""",args.profile,args.lod,args.detail)
    elif args.scope:
        result=rows(db,"""SELECT s.* FROM placed_stock s
                         JOIN placements p USING(scope,piece)
                         WHERE s.profile=? AND s.lod=? AND p.scope=? AND p.ordinal=?
                         ORDER BY s.kind,s.operator,s.id""",
                    args.profile,args.lod,args.scope,args.ordinal)
    else:
        result=report(db,args.profile,args.lod,args.limit)
    print(json.dumps(result,indent=2))
    db.close()


if __name__=='__main__':
    main()
