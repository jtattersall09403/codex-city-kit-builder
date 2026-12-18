"""Small rubble scatter and watchtower registration."""
from streets import *
import southwatch

def fragments(f):
 for i in range(30):
  with f.at(f.r.uniform(-2,2),f.r.uniform(-1,1),f.r.uniform(-.086,.071),f.r.uniform(0,pi)):
   f.box(f.r.choice(['patina','oldstone','freestone']),0,0,.038,f.r.uniform(.18,.97),f.r.uniform(.14,.684),f.r.uniform(.145,.607),.027)

def register_parts(lib):
 southwatch.register_parts(lib)
 lib.update(Rubble=fragments)
