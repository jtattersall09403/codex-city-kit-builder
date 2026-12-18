"""Shared wall, paving and street stock."""
from kit import *
lib={'Curtain':curtain,'CurtainTrimL':lambda f:curtain(f,trim=-1),'CurtainTrimR':lambda f:curtain(f,trim=1),'Throat':lambda f:curtain(f,True),'Belvedere':lambda f:tower(f,design='delta'),'Bastion':lambda f:tower(f,False,design='delta'),'Standard':flag,'Creeper':garland}
import paving
lib.update(Causeway=paving.causeway)
import streets
streets.library(lib)
def fit_defences(k,f):
 if k.startswith('CurtainTrim'):k='Curtain'
 if k in ('Belvedere','Throat','Bastion','Curtain'):
  # Add courses through the shaft, leaving door, bases, arch and roof detail undistorted
  stretch={'Throat':3.11,'Curtain':2.18}.get(k,2.25)
  def raiseZ(z):return z+stretch*np.clip((z-2.46)/(4.94 if k in ("Bastion","Belvedere") else .77),0,1)
  for faces in f.faces.values():
   for xyz,q,shift in faces:
    xyz[:,2]=raiseZ(xyz[:,2])
    if k=='Throat':xyz[:,0]*=1.228
    if np.ptp(xyz[:,2])>1.3 and np.ptp(q[:,2])>.1:q[:,2]*=np.ptp(xyz[:,2])/np.ptp(q[:,2])
  for hull in f.hulls:
   lo,hi=raiseZ(hull[2]-hull[5]/2),raiseZ(hull[2]+hull[5]/2)
   if k=="Throat":hull[0]*=1.228;hull[3]*=1.228
   hull[2],hull[5]=(lo+hi)/2,hi-lo
