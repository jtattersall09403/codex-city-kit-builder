"""Matched rooms for the occupied curtain runs. Read after the exterior survey.

Each household owns one Leaf at host/entry.1. End rooms repeat the measured
front and rear bearings from survey/wallhomes.json to the micrometre.
"""
import json
from pathlib import Path
from fabric import site_plan
import wardrooms

def quarters(survey=None):
 survey=Path(survey or Path(__file__).resolve().parents[1]/'survey/wallhomes.json')
 if not survey.is_file():return []
 fits={f['host']:f for f in json.loads(survey.read_text())['fits']}
 out=[]
 for q in wardrooms.homes(site_plan('wallhomes.json')):
  for r in fits[q.name].get('returns',[]):
   q.extend({k:r[k] for k in ('side','depth','front','rear','owner','joined')})
  out.append(q)
 return out

def register(lib,survey=None):
 for q in quarters(survey):lib[q.shell]=q.build

def rooms():
 return {q.name:q.room() for q in quarters()}
