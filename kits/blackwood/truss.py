"""Clipped timber roof lining for one-storey halls. Metres from floor datum.
Wall-line half spans W,D. Ridge measured in the long direction, centered.
Plates carry hips and jack rafters. Truss straps take the ends of the ties.
"""
from metalstock import strap
from math import ceil,sin,cos,pi,hypot
import numpy as np

def suspended(f,W,D,*,plate=3.30,rise=None,ridge=None,flue=None):
 if min(W,D)<2.4:raise ValueError('Use a simpler rafter pair on a narrow span')
 if D>W:
  with f.at(a=pi/2):
   return suspended(f,D,W,plate=plate,rise=rise,ridge=ridge,flue=(flue[1],-flue[0]) if flue else None)
 if rise is None:rise=.9125*D-.39
 if ridge is None:ridge=2*(W-D)+1.22
 end=ridge/2
 if not 0<end<W or not 1<rise<D*1.25:raise ValueError('check hip pitch and ridge length')
 if flue and (abs(flue[0])>W-.56 or abs(flue[1])>D-.56):raise ValueError('flue must fit within plate')
 z=plate+rise
 def soffit(x,y):return plate+rise*min((W-abs(x))/(W-end),1-abs(y)/D)
 B=f.box
 def spar(p,q,w,d=None,m='oak'):
  f.beam(m,p,q,w,d or w,min(.012,w*.065))
 # A continuous backed underlay shares mitred edges. Offset a second shell
 # so a moving light never sees sky through the timber or clay.
 with f.at(z=plate):
  for side in range(4):
   a,b,h=(W,D,end) if side%2==0 else (D,W,0)
   run=b if h else W-end
   with f.at(a=side*pi/2):
    for shift in (0,.054):
     def point(u,s):return [u,-b+s*run,shift+s*rise]
     pts=[point(-a,0),point(a,0),point(h,1)]
     if h:pts.append(point(-h,1))
     f.face('smoked',pts[::-1],uv=[(x,(y+b)*hypot(run,rise)/run) for x,y,q in pts[::-1]])
    if f.lod:continue
    for j in range(1,ceil(run/.388)):
     s=j/ceil(run/.388);w=a+(h-a)*s
     if w<.096:continue
     y=-b+s*run
     # Stop battens at the masonry penetration.
     spans=[(-w,w)]
     if flue:
      x0=flue[0]*cos(side*pi/2)+flue[1]*sin(side*pi/2)
      y0=flue[1]*cos(side*pi/2)-flue[0]*sin(side*pi/2)
      if abs(y-y0)<.48:spans=[(-w,min(w,x0-.424)),(max(-w,x0+.424),w)]
     for u,v in spans:
      if v-u>.06:B('cedar',(u+v)/2,y,rise*s-.046,v-u,.081,.103,.006)
    count=ceil(2*a/.579)
    for i in range(1,count):
     x=a*(2*i/count-1);s=min(1,(a-abs(x))/(a-h))
     if flue:
      if abs(x-x0)<.55 and -b-.43<y0<-b+s*run+.43:continue
     spar((x,-b,-.099),(x,-b+s*run,rise*s-.099),.134,.163)
  for s in (-1,1):
   B('oak',0,s*(D-.198),-.121,2*W,.268,.266,.014)
   B('oak',s*(W-.217),0,-.121,.268,2*D,.266,.014)
   for t in (-1,1):spar((s*W,t*D,-.092),(s*end,0,rise-.107),.205,.235)
 B('oak',0,0,z-.135,ridge+.14,.215,.263,.014)
 if flue:
  x,y=flue
  top=soffit(x,y)+.56
  B('brick',x,y,(3.424+top)/2,.695,.746,top-3.41,.016)
  B('basalt',x,y,3.456,.786,.816,.143,.016)
  for side in (-1,1):
   x0=x+side*.529
   spar((x0,y-.571,soffit(x0,y-.571)-.118),(x0,y+.571,soffit(x0,y+.571)-.118),.148)
   y0=y+side*.511
   spar((x-.532,y0,soffit(x-.532,y0)-.119),(x+.532,y0,soffit(x+.532,y0)-.119),.135)
 # Cross-ties spaced by structural bay count. Keep return knees out of windows.
 count=max(1,round(2*D/3.2))
 for j in range(count):
  y=D*(2*(j+.5)/count-1)
  level=plate-.233
  if flue and abs(y-flue[1])<.47:raise ValueError('place truss beyond flue')
  B('oak',0,y,level,2*W-.34,.269,.321,.014)
  apex=soffit(0,y)-.141
  B('oak',0,y,(level+apex)/2,.247,.243,apex-level+.12,.014)
  for s in (-1,1):
   x0=s*(W-.483)
   B('oak',x0,y,level-.248,.252,.283,.834,.012)
   spar((x0,y,level-.56),(s*(W-1.28),y,level-.113),.181,.234)
   x=s*min(1.677,end+.354)
   spar((s*.053,y,level+.209),(x,y,soffit(x,y)-.176),.174,.193)
  if f.lod:continue
  for x in (0.,-W+.522,W-.522):
   strap(f,'iron',x,y,level-.159,.124,.318,.042,.007,face=-3)
   for s in (-1,1):
    strap(f,'iron',x,y+.147*s,level+.014,.124,.027,.357,.006,face=2*s)
    for dz in (-.064,.081):
     strap(f,'bronze',x,y+s*.171,level+dz,.048,.024,.047,.009,collar=True)
