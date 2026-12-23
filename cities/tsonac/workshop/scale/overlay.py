"""Build a local HTML contact viewer. Each SVG is a separate plane above the unchanged PNG."""
from measure import HERE, SQUARE, ring, read, MARKS, RINGS
import json

HEADER = """<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Tsonac · Scale and sightlines</title>
<style>
body{margin:0;background:#142123;color:#e2efea;font:16px/1.45 system-ui}
main{max-width:1240px;margin:auto;padding:1rem 3vw 2rem}
h1{font:30px Georgia;margin:0 0 12px}
h1 em{color:#d9b880;font:13px system-ui;text-transform:uppercase;letter-spacing:.12em;margin-left:10px}
nav,form{display:flex;flex-wrap:wrap;gap:6px 14px;margin:.65rem 0}
button{background:#26383b;border:1px solid #48716e;border-radius:4px;padding:.45rem .7rem;color:#e1efe9;cursor:pointer}
button:hover,button[aria-pressed=true]{background:#91dfcd;color:#142124}
label{font-size:.9rem} input{accent-color:#86e3d3}
figure{margin:0}.frame{position:relative}.frame img{display:block;width:100%;height:auto}
svg{position:absolute;inset:0;width:100%;height:100%;fill:none;stroke-width:2.6;stroke:#76ffdf}
.observed{stroke:#ffcb62}.envelopes{stroke:#fff}.figures{stroke:#92e8ff}.faint{stroke-dasharray:7 6}
text{stroke:#141710;fill:#fff;stroke-width:5;paint-order:stroke;font:bold 18px system-ui}
figcaption{background:#1d3034;padding:.75rem 1rem}small{color:#a7beba}.ordinary{color:#92e8ff}
a{color:#a8e9dc} p{margin:.75rem 0}
</style><main>
<h1>Tsonac <em>Scale and sightlines</em></h1>
<nav aria-label="Observer"></nav>
<form>
<label><input type="checkbox" checked value="observed"><span style="color:#ffcb62">Gold · study marks</span></label>
<label><input type="checkbox" checked value="proposed"><span style="color:#76ffdf">Mint · proposed controls</span></label>
<label><input type="checkbox" checked value="envelopes">White · forge and adjacent plots</label>
<label><input type="checkbox" checked value="figures"><span class="ordinary">Blue · adult and eye height</span></label>
<label><input type="checkbox" checked value="rings">Ring trials</label>
</form>
"""

FOOTER = """<p><small>The paintings stay fixed. Dashed lines connect observed marks to proposed locations. Blue bars represent a 1.83 m adult, with a crossbar at the 1.65 m eye. Aerial ring widths are projected at paving height. Solid mint indicates a 6.9 m radius, dotted mint 8 m. White outlines show the forge plot, dashed white the two adjacent plots. The outlines allow for the entire building volume and ignore occlusion.</small></p>
<a href="README.md">Reading notes</a> · <a href="report.json">Measurements</a>
</main><script>
const views = [...document.querySelectorAll('figure')], nav = document.querySelector('nav');
const buttons = views.map((v,i)=>{
  const b = document.createElement('button'); b.textContent = v.dataset.label;
  b.onclick = ()=>{views.forEach((f,n)=>{f.hidden=i!==n;buttons[n].setAttribute('aria-pressed',n===i)})};
  nav.appendChild(b);return b;
});
buttons[0].click();
const controls = [...document.querySelectorAll('input')];
for (const c of controls) c.onchange=()=>{
  for (const g of document.querySelectorAll('g'))
    g.style.display = controls.some(t=>!t.checked && g.classList.contains(t.value))?'none':'';
};
</script></html>
"""


def line(a,b,style=''):
    return f'<line class="{style}" x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}"/>'


def label(p,name):
    return f'<text x="{p[0]+11:.1f}" y="{p[1]-8:.1f}">{name}</text>'


def path(pts):
    return '<polygon points="'+' '.join(f'{x:.1f},{y:.1f}' for x,y in pts)+'"/>'


def group(kind,body):
    return f'<g class="{kind}">{body}</g>\n'


def observed(p):
    return group('observed',f'<circle cx="{p[0]}" cy="{p[1]}" r="8"/>')


def prediction(mark,name):
    p,q = mark['projected'],mark['seen']
    x,y = p
    return (group('proposed',line((x-8,y),(x+8,y))+line((x,y-8),(x,y+8))+label(p,name))
            +group('observed proposed',line(p,q,'faint'))+observed(q))


def adult(foot,eye,head):
    x,y = eye
    return group('figures',line(foot,head)+line((x-7,y),(x+7,y)))


def panel(name,src,size,svg,note):
    return (f'<figure hidden data-label="{name}"><div class="frame"><img src="../../concepts/{src}" alt="{name} study">'
            f'<svg viewBox="0 0 {size[0]} {size[1]}" aria-label="Measurement overlay">{svg}</svg></div>'
            f'<figcaption>{note}</figcaption></figure>\n')


def aerial(k,d,camera):
    content = group('envelopes',path(d['forgeHull']))
    content += group('envelopes faint',''.join(path(x['hull']) for x in d['adjacent'].values()))
    for name,mark in d['marks'].items():
        content += prediction(mark,name)
    for r,kind in [(6.9,'rings'),(8,'rings faint')]:
        content += group(kind,path(ring(camera,d['size'],r,64)))
    for fig in d['figures']:
        x,y0,y1 = fig['mark']
        content += group('observed',line((x-5,y0),(x+5,y0))+line((x-5,y1),(x+5,y1)))
        content += adult([x,y1],fig['eye'],fig['head'])
    a,b = d['ringSpan']
    y = d['marks']['Hist']['seen'][1]
    content += group('observed',line([a,y-8],[a,y+8])+line([b,y-8],[b,y+8]))
    g = d['marks']['WestWay']['relativeX']
    note = (f'High way relative to Hist, study {g[0]:+g} px, projected {g[1]:+g} px. '
            f'Forge mark lies {d["forgeHullGapPx"]} px from the proposed plot envelope. '
            f'Ring span {b-a} px in study, {d["diametersPx"][1]} px at 6.9 m radius.')
    return panel(k,'Tsonac-Discovery.png' if k=='Discovery' else 'compass/'+k.lower()+'.png',d['size'],content,note)


def civic(k,d):
    content = ''
    for name,mark in [('Door',[970,478]),('Xanmeer',[888,107]),('Minders',[472,674])]:
        c = d['controls'][name]
        content += prediction(dict(projected=c['foot'],seen=mark),name)
        if name!='Xanmeer':
            content += adult(c['foot'],c['eye'],c['head'])
    content += group('rings',line([d['ringLeft'],669],[d['ringLeft'],822],'faint'))
    content += group('observed',line([810,706],[810,763]))
    note = (f'Fixed 1.65 m eye, {d["pose"][2]} mm lens. The left edge of the 6.9 m ring projects at x = '
            f'{d["ringLeft"]:.0f} against approximately 810 in the study. The left figure marks the shop area only.')
    return panel('Square · '+k,f'studies/{SQUARE}.png',[1672,941],content,note)


def render(data):
    views = read('views.json')
    return (HEADER+''.join(aerial(k,data['aerial'][k],views[k]) for k in MARKS)
            +''.join(civic(k,d) for k,d in data['civic'].items())+FOOTER)


if __name__=='__main__':
    (HERE/'index.html').write_text(render(json.loads((HERE/'report.json').read_bytes())))
