"""Seat reach: every seating row of the ring is walkable both ways from each gate aisle, on both meshes."""
import sys,json,math,argparse
import numpy as np
def table(v,cl,centre,*,n,rows,inner,outer,gates,hubs):
 """Rows reached per gate. `v` are walk span centres, `cl` their two-way components, `hubs` one span index per gate."""
 cx,cy,cz=centre;r=np.hypot(v[:,0]-cx,v[:,1]-cy)
 sector=np.round(np.arctan2(v[:,0]-cx,-(v[:,1]-cy))*n/math.tau).astype(int)%n
 depth=(outer-inner)/rows;row=np.clip(((r-inner)/depth).astype(int),0,rows-1)
 # The bank is everything above the sand between the podium and the drum, outside the gate aisles.
 bank=(r>inner+.05)&(r<outer+.12)&(v[:,2]>cz+.25)&(v[:,2]<cz+rows*.4+2.5)&~np.isin(sector,gates)
 out=[];free=n-len(gates)
 for g,h in zip(gates,hubs):
  seen=bank&(cl==cl[h])
  for j in range(rows):
   spans=int((bank&(row==j)).sum());got=int((seen&(row==j)).sum());held=len(set(sector[seen&(row==j)].tolist()))
   out.append(dict(gate=int(g),row=j,spans=spans,joined=got,sectors=held,of=free,reached=bool(spans and got==spans and held==free)))
 return out
def survey(vis,plan,seat):
 import navigate
 from scipy.spatial import cKDTree
 from scipy.sparse import csr_matrix
 from scipy.sparse.csgraph import connected_components
 g=navigate.grid(vis);m=len(g);cx,cy,cz=plan['centre']
 v=g[:,1:4].astype('f');v*=np.array([16,-16,8])/70;v+=np.array([-312+8/70,260-8/70,-12])
 to=np.zeros(g[-1,0]+1,'i');to[g[:,0]]=np.arange(m);nb=g[:,4:];p,q=np.where(nb>=0);t=to[nb[p,q]]
 near=np.hypot(v[:,0]-cx,v[:,1]-cy)<seat['outer']*3;keep=near[p]&near[t]
 _,cl=connected_components(csr_matrix((np.ones(keep.sum()),(p[keep],t[keep])),shape=(m,m)),directed=True,connection='strong')
 # Each gate aisle is entered at mid bank on the gate bearing.
 mid=(seat['inner']+seat['outer'])/2;tree=cKDTree(v)
 hubs=[int(tree.query([cx+mid*math.sin(math.tau*s/seat['n']),cy-mid*math.cos(math.tau*s/seat['n']),cz])[1]) for s in seat['gates']]
 return table(v,cl,plan['centre'],hubs=hubs,**seat)
def main():
 sys.path.insert(0,'src')
 ap=argparse.ArgumentParser();ap.add_argument('--strict',action='store_true');ap.add_argument('--out',default='Review/seat-reach.json');o=ap.parse_args()
 import rings
 plan=json.load(open('plans/arena.json'));s=rings.seating(plan)
 seat=dict(n=36,rows=s['rows'],inner=8.25,outer=12.88,gates=s['gates'])
 report={k:survey(vis,plan,seat) for k,vis in (('render',True),('collision',False))}
 bad=[(k,x['gate'],x['row']) for k,rowsets in report.items() for x in rowsets if not x['reached']]
 for k,rowsets in report.items():
  for x in rowsets:print(k,'gate',x['gate'],'row',x['row'],x['joined'],'of',x['spans'],'spans',x['sectors'],'of',x['of'],'sectors')
 json.dump(dict(seating=dict(rows=s['rows'],gates=list(s['gates']),stairs=list(s['stairs']),depth=round((seat['outer']-seat['inner'])/s['rows'],3)),streams=report,unreached=bad),open(o.out,'w'),indent=1)
 if bad and o.strict:raise SystemExit(f'{len(bad)} seating rows are not reached')
if __name__=='__main__':main()
