import argparse, json, pathlib, xml.etree.ElementTree as E

def render(s, out):
    w,h=s.get('width',1000),s.get('height',600)
    if not all(isinstance(v,(int,float)) and v>0 for v in (w,h)): raise ValueError('Invalid canvas')
    nodes=s['nodes']; ids=[n['id'] for n in nodes]
    if len(ids)!=len(set(ids)): raise ValueError('Duplicate node IDs')
    allids=ids+[e['id'] for e in s.get('edges',[])]
    if len(allids)!=len(set(allids)): raise ValueError('Duplicate element IDs')
    for n in nodes:
        if not n.get('source'): raise ValueError('Missing node provenance: '+n['id'])
        x,y,bw,bh=[n[k] for k in ('x','y','width','height')]
        if min(x,y)<0 or min(bw,bh)<=0 or x+bw>w or y+bh>h: raise ValueError('Node outside canvas: '+n['id'])
    for e in s.get('edges',[]):
        if e['from'] not in ids or e['to'] not in ids: raise ValueError('Dangling edge')
        if not e.get('source'): raise ValueError('Missing edge provenance')
        if len(e['points'])<2: raise ValueError('Route requires at least two points')
        if any(not(0<=x<=w and 0<=y<=h) for x,y in e['points']): raise ValueError('Route outside canvas')
    ns='http://www.w3.org/2000/svg'; E.register_namespace('',ns)
    def el(parent,tag,attrs={},text=None):
        z=E.SubElement(parent,'{'+ns+'}'+tag,{k:str(v) for k,v in attrs.items()}); z.text=text; return z
    root=E.Element('{'+ns+'}svg',{'viewBox':f'0 0 {w} {h}','width':str(w),'height':str(h)})
    el(root,'title',text=s.get('title','Scientific workflow'))
    defs=el(root,'defs'); marker=el(defs,'marker',{'id':'arrow','viewBox':'0 0 10 10','refX':9,'refY':5,'markerWidth':7,'markerHeight':7,'orient':'auto-start-reverse'})
    el(marker,'path',{'d':'M 0 0 L 10 5 L 0 10 z','fill':'#34495e'})
    el(root,'rect',{'width':w,'height':h,'fill':'white','id':'background'})
    edges=el(root,'g',{'id':'relations','fill':'none','stroke':'#34495e','stroke-width':2})
    for e in s.get('edges',[]):
        g=el(edges,'g',{'id':e['id']}); el(g,'title',text=e['source'])
        a={'points':' '.join(f'{x},{y}' for x,y in e['points']),'marker-end':'url(#arrow)'}
        if e.get('uncertain'): a['stroke-dasharray']='6 4'
        el(g,'polyline',a)
    layer=el(root,'g',{'id':'entities'})
    for n in nodes:
        g=el(layer,'g',{'id':n['id']}); el(g,'title',text=n['source'])
        el(g,'rect',{k:n[k] for k in ('x','y','width','height')} | {'rx':8,'fill':'#e8f2f8','stroke':'#21618c','stroke-width':2})
        lines=n['label'].split('\n'); size=s.get('font_size',18)
        t=el(g,'text',{'x':n['x']+n['width']/2,'y':n['y']+n['height']/2-(len(lines)-1)*size*.6,'text-anchor':'middle','dominant-baseline':'middle','font-family':s.get('font_family','sans-serif'),'font-size':size,'fill':'#17202a'})
        for i,line in enumerate(lines): el(t,'tspan',{'x':n['x']+n['width']/2,'dy':0 if i==0 else size*1.2},line)
    legend=el(root,'g',{'id':'legend'})
    el(legend,'text',{'x':20,'y':h-20,'font-family':s.get('font_family','sans-serif'),'font-size':14},s.get('legend','Solid arrow: documented sequence; dashed arrow: unresolved'))
    out.mkdir(parents=True,exist_ok=True)
    E.ElementTree(root).write(out/'figure.svg',encoding='utf-8',xml_declaration=True)
    (out/'figure-spec.json').write_text(json.dumps(s,ensure_ascii=False,indent=2),encoding='utf-8')
    (out/'checks.json').write_text(json.dumps({'structural_status':'pass','nodes':len(nodes),'edges':len(s.get('edges',[])),'visual_review':'required','scientific_review':'required','exports':'SVG only; render PNG/PDF separately'},indent=2),encoding='utf-8')

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('spec'); p.add_argument('--out',required=True); a=p.parse_args()
    render(json.loads(pathlib.Path(a.spec).read_text(encoding='utf-8-sig')),pathlib.Path(a.out))
