"""Evidence-linked SVG compiler. Standard library only; see references/interface.md."""
import argparse, json, math, re, hashlib
from pathlib import Path
import xml.etree.ElementTree as E

NS='http://www.w3.org/2000/svg'
E.register_namespace('', NS)
KINDS={'activation','inhibition','binding','phosphorylation','ubiquitination','recruitment','transport','association'}
def el(parent, tag, text=None, **attrs):
    obj=E.SubElement(parent, '{'+NS+'}'+tag, {k.replace('_','-'):str(v) for k,v in attrs.items()})
    if text is not None: obj.text=str(text)
    return obj
def read(path): return json.loads(Path(path).read_text(encoding='utf-8-sig'))
def check(s):
    evidence=s['evidence']; nodes=s['nodes']; edges=s.get('edges',[])
    ids=[x['id'] for x in nodes+edges+s.get('compartments',[])]
    if len(ids)!=len(set(ids)): raise ValueError('Duplicate scene IDs')
    if any(not re.fullmatch(r'[A-Za-z][\w.-]*',x) or x.startswith('sys-') for x in ids): raise ValueError('IDs must be XML-safe and not start sys-')
    nd={x['id']:x for x in nodes}
    for x in nodes+edges:
        if not x.get('evidence'): raise ValueError('Missing evidence: '+x['id'])
        for ref in x['evidence']:
            if ref not in evidence or not evidence[ref].get('source') or not evidence[ref].get('locator'): raise ValueError('Unresolved evidence: '+str(ref))
    for n in nodes:
        if not n.get('label') or not n.get('kind'): raise ValueError('Missing node identity')
        for k in ('x','y','w','h'):
            if not isinstance(n.get(k), (int,float)) or not math.isfinite(n[k]): raise ValueError('Invalid node geometry')
        if n['w']<=0 or n['h']<=0: raise ValueError('Nonpositive node size')
    for e in edges:
        if e['source'] not in nd or e['target'] not in nd: raise ValueError('Dangling edge: '+e['id'])
        if e['kind'] not in KINDS: raise ValueError('Unknown relation: '+e['kind'])
        if e['kind'] in {'phosphorylation','ubiquitination','recruitment','transport'} and not e.get('label'): raise ValueError('Modification/transport must have explicit label')
        if e['source']==e['target'] and len(e.get('via',[]))<2: raise ValueError('Self loops need explicit exterior waypoints')
    warnings=[]
    for i,a in enumerate(nodes):
        if a['x']<0 or a['y']<0 or a['x']+a['w']>s['width'] or a['y']+a['h']>s['height']: warnings.append('Node out of canvas: '+a['id'])
        for b in nodes[i+1:]:
            if max(a['x'],b['x'])<min(a['x']+a['w'],b['x']+b['w']) and max(a['y'],b['y'])<min(a['y']+a['h'],b['y']+b['h']): warnings.append('Node overlap: '+a['id']+'/'+b['id'])
    return warnings
def center(n): return (n['x']+n['w']/2,n['y']+n['h']/2)
def boundary(n, p, gap=7):
    cx,cy=center(n); dx,dy=p[0]-cx,p[1]-cy
    if dx==0 and dy==0: raise ValueError('Coincident route points')
    t=min((n['w']/2)/abs(dx) if dx else float('inf'), (n['h']/2)/abs(dy) if dy else float('inf'))
    length=math.hypot(dx,dy)
    return (cx+dx*t+gap*dx/length,cy+dy*t+gap*dy/length)
def line(g, points, kind, dashed=False):
    p=el(g,'polyline',points=' '.join(f'{x:.2f},{y:.2f}' for x,y in points),fill='none',stroke='#334155',stroke_width=2)
    if dashed: p.set('stroke-dasharray','6 4')
    if kind in ('binding','association'): return
    x,y=points[-1]; a,b=points[-2]; dx,dy=x-a,y-b; length=math.hypot(dx,dy)
    if not length: raise ValueError('Zero-length final edge segment')
    ux,uy=dx/length,dy/length; vx,vy=-uy,ux
    if kind=='inhibition': el(g,'line',x1=x+7*vx,y1=y+7*vy,x2=x-7*vx,y2=y-7*vy,stroke='#334155',stroke_width=2.5)
    else: el(g,'polygon',points=f'{x},{y} {x-10*ux+4*vx},{y-10*uy+4*vy} {x-10*ux-4*vx},{y-10*uy-4*vy}',fill='#334155')
def compose(s, dest):
    warnings=check(s)
    root=E.Element('{'+NS+'}svg',{'width':str(s['width']),'height':str(s['height']),'viewBox':f"0 0 {s['width']} {s['height']}"})
    el(root,'title',s.get('title','Mechanism diagram'))
    el(root,'rect',x=0,y=0,width=s['width'],height=s['height'],fill='white')
    cg=el(root,'g',id='sys-compartments')
    for c in s.get('compartments',[]):
        g=el(cg,'g',id=c['id']); el(g,'rect',x=c['x'],y=c['y'],width=c['w'],height=c['h'],rx=14,fill=c.get('fill','#f1f5f9'),stroke='#94a3b8')
        el(g,'text',c['label'],x=c['x']+12,y=c['y']+22,font_family='sans-serif',font_size=15,fill='#475569')
    eg=el(root,'g',id='sys-relations'); ng=el(root,'g',id='sys-entities'); lg=el(root,'g',id='sys-labels')
    nodes={n['id']:n for n in s['nodes']}
    for e in s.get('edges',[]):
        a,b=nodes[e['source']],nodes[e['target']]; via=e.get('via',[])
        pts=[boundary(a,via[0] if via else center(b))]+via+[boundary(b,via[-1] if via else center(a))]
        g=el(eg,'g',id=e['id'],data_evidence=' '.join(e['evidence']),data_kind=e['kind'],data_source=e['source'],data_target=e['target'])
        el(g,'title',json.dumps({k:s['evidence'][k] for k in e['evidence']},ensure_ascii=False))
        line(g,pts,e['kind'],e.get('uncertain',False))
        if e.get('label'):
            x,y=e.get('label_at',[(pts[0][0]+pts[-1][0])/2,(pts[0][1]+pts[-1][1])/2-10])
            el(lg,'text',e['label'],id='sys-label-'+e['id'],x=x,y=y,text_anchor='middle',font_family='sans-serif',font_size=13,fill='#334155')
    for n in s['nodes']:
        g=el(ng,'g',id=n['id'],data_evidence=' '.join(n['evidence']),data_kind=n['kind'])
        el(g,'title',json.dumps({k:s['evidence'][k] for k in n['evidence']},ensure_ascii=False))
        el(g,'rect',x=n['x'],y=n['y'],width=n['w'],height=n['h'],rx=0 if n['kind']=='gene' else 12,fill=n.get('fill','#ffffff'),stroke=n.get('stroke','#0072B2'),stroke_width=2)
        lines=n['label'].split('\n'); size=n.get('font_size',16)
        if max(map(len,lines))*size*.57>n['w']-16: warnings.append('Possible label overflow: '+n['id'])
        for i,t in enumerate(lines): el(g,'text',t,x=n['x']+n['w']/2,y=n['y']+n['h']/2+(i-(len(lines)-1)/2)*size*1.25+size*.35,text_anchor='middle',font_family='sans-serif',font_size=size,font_style='italic' if n['kind']=='gene' else 'normal',fill='#172033')
    legend=el(root,'g',id='sys-legend'); lx,ly=s.get('legend_at',[24,s['height']-40])
    types=sorted({e['kind'] for e in s.get('edges',[])})
    for i,k in enumerate(types):
        y=ly+i*25; line(legend,[(lx,y),(lx+42,y)],k)
        el(legend,'text',k,x=lx+54,y=y+5,font_family='sans-serif',font_size=13)
        if y+10>s['height']: warnings.append('Legend exceeds canvas; move legend_at or increase height')
    if any(e.get('uncertain') for e in s.get('edges',[])):
        y=ly+len(types)*25; line(legend,[(lx,y),(lx+42,y)],'association',True); el(legend,'text','Hypothesis / uncertain',x=lx+54,y=y+5,font_family='sans-serif',font_size=13)
    dest=Path(dest); dest.parent.mkdir(parents=True,exist_ok=True)
    E.ElementTree(root).write(dest,encoding='utf-8',xml_declaration=True)
    report={'status':'needs_visual_review','warnings':warnings,'node_count':len(nodes),'edge_count':len(s.get('edges',[])),'sha256':hashlib.sha256(dest.read_bytes()).hexdigest()}
    dest.with_suffix('.audit.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    dest.with_suffix('.evidence.json').write_text(json.dumps(s,ensure_ascii=False,indent=2),encoding='utf-8')
    return report
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('scene'); p.add_argument('svg'); a=p.parse_args()
    print(json.dumps(compose(read(a.scene),a.svg)))
