"""Arcaded retaining wall, grade-fitted ceremonial flights, vented two-pitch roofs."""
from fabric import *
import backing
from terrace_parts import retain, guard, parapet, tread, flight, cheek, pitched, register
def place(lib,put,at,roads):
 trace=[]
 register(lib)
 A=at(0,0,0,'Upper terraces',0)
 parapet(A,[(-32.82,24,11.3),(-33.63,14,11.3),(-32.96,-6.5,11.3),(-31.77,-13.81,11.3),(-26,-18.332,11.3),(-14.3,-18.331,11.3),(-2.181,-18.476,11.3)],(),trace=trace)
 parapet(A,[(5.228,-18.45,11.3),(19.327,-18.101,11.3),(25.54,-17.764,11.3),(30.71,-15.73,11.3),(34.642,-9.531,11.3),(35.56,6.785,11.3)],(),trace=trace)
 parapet(A,[(12,34.97,11.3),(-2,33.82,11.3),(-17.91,32.93,11.3),(-25.493,31.14,11.3),(-31.726,27.988,11.3)],(),trace=trace)
 points=list(map(np.asarray,roads['Triumph']))
 import processional
 processional.build(lib,A,points)
 parapet(A,[(28.5,32.04,11.3),(23,34.97,11.3),(12,34.97,11.3)],(),trace=trace)
 return trace
