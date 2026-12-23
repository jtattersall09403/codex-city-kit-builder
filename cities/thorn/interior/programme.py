"""Who lives and works in every interior of Thorn, what each room is for, and what makes it its own.

HOUSE gives each building its household, trade, look and room recipes. A recipe is a list of steps:
(role, fitting or None, width, where, note). Places: back, far, face (opposite the door), door, light, party, mid.
Names of people are the furnishing agent's and the lead's to cast; what stands here is read from
authority/assignments.json, or is a proposal and says so.
"""
import numpy as np
import fittings as F_

S = lambda role, fit=None, w=None, want='any', note='', **k: dict(role=role, fit=fit, w=w, want=want, note=note, **k)
M = lambda role, w, d, note='', kind=None: dict(role=role, mid=(w, d), kind=kind, note=note)

HALL = [S('cook', 'hearth', None, 'face', 'the pot hangs here; keep the slab clear'), S('store', 'press', 1.9, 'back'), M('eat', 1.5, .85, 'table and stools'), S('sit', 'bench', 1.6, 'light'), S('prepare food', 'worktop', 1.4, 'back'), S('household chest', None, 1.1, 'party', 'keep the lid free to lift', d=.6), S('wash', 'basin', None, 'any')]
SLEEP = [S('sleep', 'bunk', None, 'far', 'the couple\'s bed'), S('sleep', 'bunk', None, 'party', 'children or a parent'), S('ancestors', 'niche', None, 'face', 'the household\'s ancestor things'), S('clothes chest', None, 1.1, 'any', '', d=.6), S('mend and write', None, 1.3, 'light', 'small table by the window', d=.7), S('sit', 'bench', 1.3, 'light')]
LOFT = [S('sleep', 'bunk', None, 'far', 'lodger or eldest child'), S('store', 'press', 1.5, 'back'), M('bales and jars', 1.4, 1.0), S('store', None, 1.6, 'party', 'sacks against the wall', d=.7)]
ANNEX = [S('work', 'worktop', 1.7, 'light'), S('store', 'press', 1.6, 'back'), S('goods', None, 1.6, 'party', '', d=.8), M('work floor', 1.4, 1.2, 'kept clear to work on')]
HUT = [M('cook', 1.7, 1.3, 'open clay hearth, stools round it', 'firepit'), S('sleep', 'bunk', None, 'far'), S('store', 'press', 1.5, 'back'), S('sit', 'bench', 1.5, 'light'), S('baskets and nets', None, 1.4, 'party', '', d=.6), S('sleep', 'bunk', None, 'party', 'second sleeping place'), S('prepare food', 'worktop', 1.2, 'light')]


def _recipe(c, r):
    ground = r.level == 0; lots = c.lots; first = r.lot == lots[0]
    if r.style == 'reed': return HUT if first else [S('sleep', 'bunk', None, 'far'), S('store', 'press', 1.5, 'back'), S('work', 'worktop', 1.3, 'light'), S('drying', 'rails', 1.5, 'party'), M('mats', 1.2, .9)]
    if ground: return HALL if first else ANNEX
    return SLEEP if r.level == 1 else LOFT


def look(c, r): return {}


def finish(c):
    for r in c.rooms:
        F = F_.Floor(r); r.F = F
        for q in _recipe(c, r):
            if 'mid' in q: ok = F_.middle(c, r, F, *q['mid'], q['role'], q['kind'], q['note'])
            else: ok = F_.put(c, r, F, q['fit'], q['w'], q['want'], q['role'], note=q['note'], d=q.get('d'))
        F_.piers(c, r); F_.springs(c, r); F_.lights(c, r, F, max(1, round(r.poly.area/26)))
        if not F.joined(): c.fault.append(r.id+' has no clear route')
