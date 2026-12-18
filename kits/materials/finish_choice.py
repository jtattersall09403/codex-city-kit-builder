"""Optional finishes for named pieces in a single exterior build.

Validate human-authored options against the registry and material profiles
once. Apply to packed groups in both streams, after all oak-specific work.
All instances of a piece share the same finish. Crosscuts can be shared by
several kinds of timber, so opt in to weathered ends only on suitable pieces.
"""
import re
import grey_oak

SIDES='weatheredOak'
ENDS='weatheredOakWithEnds'

def validate(options,keys=None,meta=None):
 """Return a JSON-ready plan. Empty options preserve the original materials."""
 if not isinstance(options,dict) or set(options)-{SIDES,ENDS}:
  raise ValueError('expected finish options weatheredOak or weatheredOakWithEnds')
 selected=set()
 for group,names in options.items():
  if not isinstance(names,list):raise ValueError(group+' must be a list of piece names')
  for key in names:
   if not isinstance(key,str) or not re.fullmatch('[A-Za-z0-9_-]+',key):
    raise ValueError('invalid finish piece name')
   if key in selected:raise ValueError('duplicate finish selection '+key)
   selected.add(key)
 if keys is not None:
  missing=selected.difference(keys)
  if missing:raise ValueError('unknown finish pieces '+', '.join(sorted(missing)))
 if meta is not None and selected:
  pairs=[('oak',grey_oak.KEY)]
  if options.get(ENDS):pairs.append(('endgrain',grey_oak.CUT))
  for base,finish in pairs:
   if finish not in meta or base not in meta:
    raise ValueError('missing oak material for '+finish+', bake grey_oak.py --ends')
   if meta[base][0]!=meta[finish][0]:
    raise ValueError('texture repeat mismatch for '+finish)
 return {k:list(v) for k,v in options.items()}

def apply(key,out,options):
 """Rename groups without copying, resampling or changing their vertex buffers.

 Some distant models omit the joinery or use a single material for the beam.
 grey_oak.dress preserves those omissions.
 """
 ends=key in options.get(ENDS,())
 if not ends and key not in options.get(SIDES,()):return out
 return grey_oak.dress(out,ends=ends)

def apply_index(model,meta,options):
 """Dress an already packed settlement, keeping byte offsets and groups intact."""
 keys=options.get(SIDES,[])+options.get(ENDS,[])
 if not keys:return
 for key in keys:
  piece=model['pieces'][key]
  near={m for m,_,_ in piece['0']}
  if 'oak' not in near:raise ValueError('no structural oak in '+key)
  if key in options.get(ENDS,[]) and 'endgrain' not in near:
   raise ValueError('no oak endgrain in '+key)
  for level in ('0','1'):
   groups={m:(offset,n) for m,offset,n in piece[level]}
   if len(groups)!=len(piece[level]):raise ValueError('duplicate material group in '+key)
   piece[level]=[[m,offset,n] for m,(offset,n) in apply(key,groups,options).items()]
 used={m for p in model['pieces'].values() for level in ('0','1') for m,_,_ in p[level]}
 import finish
 model['surfaces']=finish.surfaces(meta,sorted(used))
