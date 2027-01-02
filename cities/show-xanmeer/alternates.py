"""Spare models for changes of state. No extra references in the still scene."""
from place import piece
import engines
import marks
import hydraulics
import pictures


def stock():
    result = {}
    def add(label, make, **kw):
        key, mesh = piece(make,kw)
        if mesh.count > 6000: raise ValueError((label,mesh.count))
        result[label] = key
        return mesh

    for sign in pictures.SUBJECTS:
        plain, painted = [add(sign+suffix,pictures.tablet,subject=sign,wet=wet)
                          for wet,suffix in ((False,'-dry'),(True,'-painted'))]
        # Interchangeable without changing either collision or silhouette.
        assert plain.boxes == painted.boxes and plain.count == painted.count
        for k,parts in plain.parts.items():
            for a,b in zip(parts,painted.parts[k],strict=True):
                assert (a[0] == b[0]).all()
    for name in ('vessel','collar','nest','print_mark'):
        add(name,getattr(hydraulics,name))
    add('swing',engines.spikes)
    add('fall',engines.plate,w=1.68,d=.78,h=.86,subject=None)
    add('pull',engines.chain_run,length=1.36)
    add('raised-chain',engines.chain_run,length=.31)
    add('reflected',pictures.tablet,subject='bird',invert=True)
    for i,label in enumerate(('straight','fork','elbow')):
        lines = [('rust',7,((0,61),(48,61),(100,61))),
                 ('jade',7,((0,39),(48,39),(100,39)))]
        if i: lines[0] = ('rust',7,((0,61),(48,61),(100,91)))
        if i==2: lines[1] = ('jade',7,((0,39),(48,39),(100,69)))
        add(label,pictures.tablet,w=3.,h=1.2,subject=lines)
    for i in range(3):
        row = [(c,w/3,tuple(((x+100*j)/3,y) for x,y in pts))
               for j in range(3) if j!=i for c,w,pts in pictures.drawing('bearer')]
        add('gap-'+str(i),pictures.tablet,w=4.5,h=1.5,subject=row)
    for part in ('left','right','lintel','leaf'):
        for painted in (False,True):
            add('portal-'+part+('-painted' if painted else '-dry'),pictures.picture_gate,
                part=part,invert=True,wet=painted)
    add('four-eye-ram',engines.load,paired=False,w=6.1,d=6.1,h=2.74)
    for name,length in (('low',5.),('high',1.)):
        add('ram-chain-'+name,engines.chain_run,length=length,link=.25,bar=.036)
    add('plain-hand-stone',marks.palm,wet=False)
    for side in ('left','right'):
        for missing in (None,0,1,2,3,4):
            add(side+'-'+('whole' if missing is None else 'minus-'+str(missing)),
                marks.palm,left=side=='left',missing=missing)
        add(side+'-pierced',marks.palm,left=side=='left',hole=True)
    for finish in (False,True):
        name = 'painted' if finish else 'plain'
        for j in range(4):
            add('tree-'+name+'-'+str(j),pictures.tablet,subject='tree',w=6.4,h=7.2,
                wet=finish,count=4,course=j)
        add('print-'+name,engines.plate,subject='foot' if finish else None)
        add('sill-'+('scored' if finish else 'whole'),marks.threshold,scored=finish)
    for pose in ('standing','fallen','gap','carrying'):
        add('bay-'+pose,marks.figure,pose=pose)
    return result


if __name__ == '__main__':
    from lite import nif
    from place import MADE
    for label,key in stock().items():
        m = MADE[key]
        nif.standing(dict(path='ARGXan'+key,parts=m.merged(),boxes=m.boxes,hulls=m.hulls))
        print(label,key,m.count)
