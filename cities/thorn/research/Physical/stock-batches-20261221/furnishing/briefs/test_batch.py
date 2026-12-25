"""Run from this folder with the workshop root as argument."""
from copy import deepcopy
from pathlib import Path
import sys
import batch

def negative(label,operation):
    try:operation()
    except ValueError: print('rejected',label)
    else:raise AssertionError(label)

def test(root):
    doc=batch.decode(batch.HERE/'batch.json')
    expected=batch.verify(root,doc)
    for key,path,v in [
        ('unknown part',['cases','ExtraBay'],{}),
        ('unknown stock',['hosts','Canal25','contextOnly'],['FalseCounter']),
        ('duplicate authority',['hosts','Unknown'],{}),
        ('false use',['cases','Canal22','placement'],True),
        ('gate pier',['cases','GatePier'],{}),
        ('wrong family',['cases','Canal01','families'],['fake']),
        ('wrong host',['cases','OldKeepReturn1','host'],'MothBond'),
        ('native reserve removed',['hosts','Ulvarys','nativeExclusions'],{}),
        ('improper ownership',['hosts','Canal19','owner'],'House Dres'),
        ('false room',['hosts','MerchantHall','roomHint'],'Invented'),
        ('lost exclusion',['cases','Canal25','exclusion'],''),
        ('blocked fort route',['cases','MothBond','exclusion'],'Skip gates'),
        ('held-back reuse',['proposals','HideDryingBar','heldBack'],'HideStore'),
        ('false credit',['proposals','KeepBeltRail','state'],'installed'),
        ('source drift',['source',batch.BRIEF],''),
        ('bool as number',['schema'],True),
    ]:
        mutated=deepcopy(doc)
        obj=mutated
        for part in path[:-1]:obj=obj[part]
        obj[path[-1]]=v
        negative(key,lambda:batch.same(mutated,expected))
    class Duplicate:
        def read_bytes(self):return b'{"slot":1,"slot":2}'
    negative('duplicate input key',lambda:batch.decode(Duplicate()))
    print('source match and 17 negative controls passed')

if __name__=='__main__':test(Path(sys.argv[1]))
