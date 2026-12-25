"""Economical mid-cut ceramic cover ribs on an existing sealed roof bed.

The exposed crest follows each measured folded-roof station. Use the existing
near stock ceramic, width and spacing. Five exposed faces replace a full round tube:
feet are seated in the roof beneath, with no underside collision or material
change. Station frames remain continuous at folded roof transitions.
"""
import numpy as np


def roll(f, stations, width, *, foot=.116, crest=.047):
    """A continuous open-bottom five-facet cover roll.

    Stations are near beam centreline, including the near centre offset above
    the pan. The lower tabs descend beneath the bed and the end faces close
    the projecting roll. A developed chart uses metres in both directions.
    """
    p=np.asarray(stations,float)
    if not f.lod or f.profile!='game' or not .08<=width<=.15 or len(p)<2:
        raise ValueError('Roof mid ribs require a game mid ceramic profile')
    if not np.isfinite(p).all() or not 0<foot<.13 or not .025<=crest<=.06:
        raise ValueError('Invalid ceramic roll dimensions')
    dxy=p[-1,:2]-p[0,:2]
    dxy/=np.linalg.norm(dxy)
    across=np.r_[dxy[1],-dxy[0],0.]
    # A vertical crest retains near silhouette at the most oblique lens.
    # Foot below the centre offsets the pan's lap heights.
    profile=np.array([[-width/2,-foot],[-width/2,0.],[-width/4,crest],
                      [width/4,crest],[width/2,0.],[width/2,-foot]])
    rings=p[:,None,:]+profile[None,:,0,None]*across[None,None,:]
    rings[:,:,2]+=profile[None,:,1]
    u=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(profile,axis=0),axis=1))]
    v=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    for i in range(len(p)-1):
        for j in range(len(profile)-1):
            f.face('smoked',[rings[i,j],rings[i,j+1],rings[i+1,j+1],rings[i+1,j]],
                   uv=[(u[j],v[i]),(u[j+1],v[i]),(u[j+1],v[i+1]),(u[j],v[i+1])])
    # End closure on eaves; no bottom under the existing solid pan.
    f.face('smoked',rings[0][::-1])
    f.face('smoked',rings[-1])
