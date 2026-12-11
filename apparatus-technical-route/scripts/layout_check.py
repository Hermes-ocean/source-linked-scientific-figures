"""Conservative scene-layout diagnostics; no scientific validity claim."""
import argparse, hashlib, json, math, unicodedata
from pathlib import Path

def inside_segment(a,b,box):
    # Clip against a slightly inset rectangle; touching a border is permitted.
    x,y,w,h=box; x+=.5; y+=.5; w-=1; h-=1
    if w<=0 or h<=0:return False
    dx,dy=b[0]-a[0],b[1]-a[1]; lo,hi=0.,1.
    for p,q in [(-dx,a[0]-x),(dx,x+w-a[0]),(-dy,a[1]-y),(dy,y+h-a[1])]:
        if abs(p)<1e-12:
            if q<0:return False
        elif p<0:lo=max(lo,q/p)
        else:hi=min(hi,q/p)
        if lo>hi:return False
    return hi-lo>1e-8

def overlap(a,b):
    return min(a[0]+a[2],b[0]+b[2])-max(a[0],b[0])>.5 and min(a[1]+a[3],b[1]+b[3])-max(a[1],b[1])>.5

def audit(scene, manifest):
    warnings=[]; errors=[]
    cw,ch=scene['canvas']; mm=scene.get('width_mm',180)
    boxes={i['id']:(i['x'],i['y'],i['w'],i['h']) for i in scene['items'] if i.get('kind') in ('rect','ellipse','svg') and i.get('role')!='decoration'}
    for key,box in boxes.items():
        if not all(math.isfinite(v) for v in box):errors.append({'id':key,'problem':'nonfinite geometry'});continue
        x,y,w,h=box
        if min(w,h)<=0 or x<0 or y<0 or x+w>cw or y+h>ch:errors.append({'id':key,'problem':'box outside canvas or invalid size'})
    ids=list(boxes)
    for n,key in enumerate(ids):
        for other in ids[n+1:]:
            if overlap(boxes[key],boxes[other]):warnings.append({'id':key,'other':other,'problem':'overlapping scientific boxes; inspect intended containment'})
    for item in scene['items']:
        label=item.get('label','')
        if not label:continue
        fs=item.get('font_size',26);pt=fs*mm/cw*72/25.4
        if pt<8:warnings.append({'id':item['id'],'problem':'text below 8 pt','pt':round(pt,2)})
        if item['id'] in boxes:
            lines=label.split('\n'); width=max(sum(1.0 if unicodedata.east_asian_width(c) in ('W','F') else .56 for c in line)*fs for line in lines)
            if width>item['w']-16 or len(lines)*fs*1.22>item['h']-12:warnings.append({'id':item['id'],'problem':'estimated label overflow; verify real glyph metrics'})
    for edge in manifest['mapping']:
        if 'points' not in edge:continue
        points=edge['points']
        if any(not(math.isfinite(x) and math.isfinite(y) and 0<=x<=cw and 0<=y<=ch) for x,y in points):errors.append({'id':edge['element_id'],'problem':'route outside canvas or nonfinite'})
        for key,box in boxes.items():
            if key in (edge.get('source'),edge.get('target')):continue
            if any(inside_segment(a,b,box) for a,b in zip(points,points[1:])):warnings.append({'id':edge['element_id'],'other':key,'problem':'connector crosses unrelated scientific box'})
        if any(math.dist(a,b)<.01 for a,b in zip(points,points[1:])):warnings.append({'id':edge['element_id'],'problem':'zero length route segment'})
    edges=[e for e in manifest['mapping'] if 'points' in e]
    for i,a in enumerate(edges):
        for b in edges[i+1:]:
            if a.get('relation')==b.get('relation'):continue
            sa={tuple(sorted((tuple(x),tuple(y)))) for x,y in zip(a['points'],a['points'][1:])}
            sb={tuple(sorted((tuple(x),tuple(y)))) for x,y in zip(b['points'],b['points'][1:])}
            if sa & sb:warnings.append({'id':a['element_id'],'other':b['element_id'],'problem':'different relation types share an identical route segment; inspect ambiguous overprinting'})
    return {'status':'failed' if errors else ('review_required' if warnings else 'no_detected_layout_issue'),'errors':errors,'warnings':warnings,'not_checked':['source truth','actual font metrics','custom path bounds','edge-edge crossings','nested SVG content','rendered label positions']}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--scene',required=True);p.add_argument('--manifest',required=True);p.add_argument('--out',required=True);a=p.parse_args()
    try:
        scene=Path(a.scene);m=json.loads(Path(a.manifest).read_text(encoding='utf-8-sig'))
        if hashlib.sha256(scene.read_bytes()).hexdigest()!=m['spec']['sha256']:raise ValueError('manifest is stale: recompose after scene change')
        r=audit(json.loads(scene.read_text(encoding='utf-8-sig')),m)
    except Exception as e:r={'status':'failed','errors':[str(e)],'warnings':[]}
    Path(a.out).parent.mkdir(parents=True,exist_ok=True);Path(a.out).write_text(json.dumps(r,indent=2,ensure_ascii=False),encoding='utf-8');print(json.dumps(r,ensure_ascii=False));raise SystemExit(2 if r['status']=='failed' else 0)
