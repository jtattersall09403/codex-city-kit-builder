import stacks,works,time
t=time.time()
for k,m in {**stacks.pieces(),**works.pieces()}.items(): lo,hi=m.bounds(); print(k,m.count,len(m.parts),lo.round(2),hi.round(2),len(m.boxes),len(m.hulls))
print(time.time()-t)
