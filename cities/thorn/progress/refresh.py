"""Publish a branch-native progress page from explicit reviews and append-only run notes."""
import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote

HERE = Path(__file__).resolve().parent
CITY = HERE.parent
sys.path.insert(0, str(CITY.parents[1] / 'review'))
import work


def project(doc, baseline, previous, site, review):
    rows = {r['id']: r for r in doc['items']}
    if len(rows) != len(doc['items']) or not rows:
        raise ValueError('Empty or duplicate work items')
    if set(review) - rows.keys() or review and not site:
        raise ValueError('Review requires known IDs and a prepared site')
    checked = {}
    if site:
        if review:
            work.check_archive(site, doc)
        if json.loads((site / 'plans/work.json').read_text()) != doc:
            raise ValueError('Prepared register differs from the authored register')
        checked = {r['id']: r for r in work.analyse(doc, site)['items']}
    if previous.keys() - rows.keys():
        raise ValueError('Preserve reviewed subjects in the register')
    marks = {}
    for key, row in rows.items():
        current = checked.get(key, {})
        proof = row.get('proof' if current.get('score') == 100 else 'milestone', {})
        receipt = work.receipt(proof)
        old = previous.get(key, {})
        if key in review:
            if len(proof.get('evidence',{})) < 2:
                raise ValueError('Include measured and visual evidence')
            if (receipt == baseline.get(key, {}).get('receipt') or
                    current.get('score') is None or 'recheck' in current or
                    (current['score'] < 100 and row.get('reviewReceipt') != receipt)):
                raise ValueError(key + ' requires a fresh, valid recorded review')
            if current['score'] == 100 and not row.get('proof'):
                raise ValueError(key + ' lacks final proof')
            marks[key] = dict(score=current['score'], receipt=receipt)
        elif old.get('receipt'):
            if row.get('status') == 'verified' and not site:
                receipt = work.receipt(row.get('proof', {}))
            stale = (old['receipt'] != receipt or 'recheck' in current or not row['tested']
                     or row['status'] in ('blocked','retest')
                     or site and current.get('score') != old['score'])
            marks[key] = dict(old, recheck=True) if stale else old
        else:
            marks[key] = {}
    for key in review:
        if any(r['level'] < rows[key]['level'] and not passed(marks[i]) for i,r in rows.items()):
            raise ValueError('Earlier levels still open')
    return marks


def passed(mark):
    return mark.get('score', -1) >= 90 and not mark.get('recheck')


def count(marks):
    return sum(map(passed, marks.values()))


def chart(doc, history):
    marks = history[-1]['marks']
    series = history[-24:]
    studied = set().union(*(h['subjects'] for h in history))
    lines = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 620 394">',
             '<title>Thorn and Fort Thornmoth • Subjects at or above 90%</title>',
             '<rect width="620" height="394" rx="19" fill="#132329"/>',
             '<g font-family="DejaVu Sans, sans-serif" fill="#f6edd9">']
    def label(x,y,t,size=19,colour='#f6edd9',anchor='start'):
        lines.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{colour}" text-anchor="{anchor}">{t}</text>')
    label(26,40,'THORN   /   FORT THORNMOTH',22,'#f2c08a')
    label(594,40,f'{count(marks)} of {len(marks)} current at 90%',17,'#8ad9c1','end')
    for level, name in enumerate(('Physical stock','Reusable kits','Both sites'), 1):
        y = 92 + (level-1)*54
        ids = [r['id'] for r in doc['items'] if r['level'] == level]
        group = [marks[k] for k in ids]
        label(26,y,f'{level}   {name}',21)
        step = 279 / len(group)
        for j, mark in enumerate(group):
            x = 227 + j*step
            colour = '#8ad9c1' if passed(mark) else '#e7b476' if mark else '#8aafd0' if ids[j] in studied else '#395058'
            lines.append(f'<rect x="{x:.1f}" y="{y-18}" width="{step*0.86:.1f}" height="20" fill="{colour}" rx="3"/>')
        label(594,y,f'{sum(map(passed,group))} / {len(group)}',21,anchor='end')
    label(26,247,'Recent updates',18,'#bcd2d4')
    label(594,247,'Share at target',18,'#bcd2d4','end')
    for y in (267,343):
        lines.append(f'<path d="M32 {y} H588" stroke="#47616a"/>')
    points = [(32+i*556/max(len(series)-1,1),343-76*count(s['marks'])/len(s['marks'])) for i,s in enumerate(series)]
    if len(points)>1:
        coords = ' '.join(f'{x:.1f},{y:.1f}' for x,y in points)
        lines.append(f'<polyline points="{coords}" stroke="#8ad9c1" stroke-width="3" fill="none"/>')
    for x,y in points:
        lines.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="#8ad9c1"/>')
    def date(s):
        return datetime.fromisoformat(s['at']).strftime('%d %b %H:%M')
    label(26,376,date(series[0]),17)
    label(594,376,date(series[-1])+' UTC' if len(points)>1 else 'First update · UTC',17,anchor='end')
    return '\n'.join(lines+['</g></svg>',''])


def snapshot(evidence):
    """Include the register and status as well as the files named in this update."""
    digest = hashlib.sha256()
    paths = {'work.json', 'STATUS.md', 'kit.json', 'blocks/district.json', *evidence}
    for folder in (CITY/'workshop', CITY.parents[1]/'kits/thornmarsh'):
        paths.update(str(p.relative_to(CITY.parents[1])) for p in folder.rglob('*.py'))
    for p in sorted(paths):
        root = CITY.parents[1] if p.startswith(('cities/thorn/workshop/', 'kits/thornmarsh/')) else CITY
        path = (root/p).resolve()
        if Path(p).is_absolute() or not path.is_relative_to(root) or not path.is_file():
            raise ValueError('Missing progress input '+p)
        digest.update(p.encode()+b'\0'+hashlib.sha256(path.read_bytes()).digest())
    return digest.hexdigest()


def verify(doc, history, baseline):
    """Compare without rewriting the history or making another review."""
    if not history or snapshot(history[-1]['evidence']) != history[-1].get('inputs'):
        raise ValueError('Late changes to the build, register or evidence. Record a current update.')
    for name, expected in [('track.svg',chart(doc,history)), ('README.md',page(doc,history,baseline))]:
        if (HERE/name).read_text() != expected:
            raise ValueError('Stale progress output '+name)


def page(doc, history, baseline):
    latest = history[-1]
    marks = latest['marks']
    def links(entry):
        def label(p):
            path=Path(p)
            return path.parent.name.replace('-', ' ').title() if path.name=='README.md' else path.name
        return ' · '.join(f'[{label(p)}](../{quote(p)})' for p in entry['evidence'])
    def score(m):
        if 'score' not in m:
            return 'Pending'
        return ('Recheck' if m.get('recheck') else '🟢' if passed(m) else '🟠') + f" {m['score']}%"
    lines = ['# Thorn & Fort Thornmoth', '',
        '[Illustrated build log](https://github.com/jtattersall09403/codex-city-kit-builder/issues/1) · [City plan](../blocks/) · [Concepts](../CONCEPT.md) · [Workshop](../workshop/) · [Status](../STATUS.md) · [Register](../work.json)', '',
        f"**Current approved design: {count(marks)}/{len(marks)} subjects at 90% or above.**",
        f"**Earlier design: {count(baseline)}/{len(marks)} subjects reached 90% or above in recorded reviews.**",
        'The current count uses measured and visually reviewed evidence for the approved redesign. The earlier scores remain visible for reference and can guide reassessment.', '',
        f"**{latest['at'][:16].replace('T',' ')} UTC** · {latest['note']}", '']
    picture=next((h['render'] for h in reversed(history) if h.get('render')),None)
    if picture:
        lines += [f'![Latest workshop render](../{quote(picture)})','']
    if latest['subjects']:
        steps={row['id']:row.get('next') for row in doc['items']}
        lines += ['**Next checks**','']
        lines += [f"- {key} · {steps[key]}" for key in latest['subjects'] if steps.get(key)]
        lines.append('')
    lines += [links(latest), '',
        f'![{count(marks)} of {len(marks)} subjects at 90%](track.svg)', '',
        'Each segment is one subject. Green means at least 90% at review, amber means below target or due for recheck. Blue has a linked study and grey awaits work. Scores describe reviewed quality. Pending work has no numerical grade.', '',
        'The trend covers up to 24 updates of the current design. Refresh this page after each published run.', '']
    for level, name in doc['levels'].items():
        rows = [r for r in doc['items'] if str(r['level']) == level]
        lines += [f'## {level} · {name}', '', '| Subject | Revised | Earlier |', '|:---|:---|:---|']
        for row in rows:
            key = row['id']
            title = row['area'] if row['level'] < 3 else row['title']
            old = f"[{baseline[key]['score']}%](../research/Physical/{key}/)" if key in baseline else '—'
            title = title.replace('|','&#124;')
            short = f'{key} · {title}'
            entry = next((h for h in reversed(history) if key in h['subjects']), None)
            if entry:
                short = f"[{short}](../{quote(entry['evidence'][0])})"
            revised = 'Study' if entry and not marks[key] else score(marks[key])
            lines.append(f'| {short} | {revised} | {old} |')
        lines.append('')
    lines += ['## Review trail','','[All snapshots](history.jsonl) · [Recording a run](guide.md) · [Previous design](baseline.json)','']
    for i in reversed(range(max(0,len(history)-12),len(history))):
        h = history[i]
        lines += [f"**{h['at'][:16].replace('T',' ')} UTC** · {count(h['marks'])}/{len(h['marks'])} at target", '', h['note'],'']
        delta = [f'{k} {score(m)}' for k,m in h['marks'].items() if m and (not i or history[i-1]['marks'].get(k)!=m)]
        if delta:
            lines += [' · '.join(delta),'']
        lines += [links(h),'']
    return '\n'.join(lines)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--note')
    cli.add_argument('--check',action='store_true',help='Refuse a stale page, without appending a run')
    cli.add_argument('--render',help='City-relative path to the actual workshop render')
    cli.add_argument('--evidence', action='append', default=[])
    cli.add_argument('--site',type=Path)
    cli.add_argument('--review', action='append', default=[])
    cli.add_argument('--focus', action='append', default=[])
    args = cli.parse_args()
    if args.check:
        if args.review or args.focus or args.note or args.evidence or args.render:
            cli.error('--check is read only')
    elif not args.note or not args.evidence:
        cli.error('Supply --note and at least one --evidence file')
    if args.render:
        if Path(args.render).suffix.lower() not in ('.jpg','.png','.webp') or 'concepts' in Path(args.render).parts:
            cli.error('Supply a built render')
        if args.render not in args.evidence:
            args.evidence.append(args.render)
    for p in args.evidence:
        path = (CITY / p).resolve()
        if not path.is_relative_to(CITY) or not path.is_file() or Path(p).is_absolute():
            cli.error('Evidence must be a file inside cities/thorn')
    doc = json.loads((CITY/'work.json').read_text())
    baseline = json.loads((HERE/'baseline.json').read_text())
    log = HERE/'history.jsonl'
    history = list(map(json.loads,log.read_text().splitlines())) if log.exists() else []
    if args.check:
        verify(doc,history,baseline)
        if args.site and project(doc,baseline,history[-1]['marks'],args.site,[]) != history[-1]['marks']:
            cli.error('Prepared scores need a refresh')
        print('Current through',history[-1]['at'])
        return
    marks = project(doc,baseline,history[-1]['marks'] if history else {},args.site,args.review)
    if set(args.focus)-marks.keys() or not args.note.strip():
        cli.error('Check IDs and run note')
    run = dict(at=datetime.now(timezone.utc).isoformat(timespec='seconds'), note=args.note.strip(),
               evidence=args.evidence, subjects=sorted(set(args.review+args.focus)), marks=marks,
               check='prepared' if args.site else 'register')
    run['inputs'] = snapshot(args.evidence)
    if args.render:
        run['render'] = args.render
    history.append(run)
    svg = chart(doc, history)
    md = page(doc, history, baseline)
    (HERE/'track.svg').write_text(svg)
    (HERE/'README.md').write_text(md)
    with log.open('a') as f:
        f.write(json.dumps(run,ensure_ascii=False)+'\n')


if __name__ == '__main__':
    main()
