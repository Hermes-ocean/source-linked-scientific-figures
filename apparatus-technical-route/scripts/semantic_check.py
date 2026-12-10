"""Compare independently source-extracted semantics with composed figure metadata.
This verifies representation consistency, not the truth of the extracted evidence.
"""
import argparse,json
from pathlib import Path

def check(expected,actual):
    issues=[]
    def index(items,label):
        out={}
        for item in items:
            key=item.get('id',item.get('element_id'))
            if not key or key in out: issues.append(label+': missing/duplicate ID '+str(key))
            out[key]=item
        return out
    exp=index(expected['entities']+expected['relations'],'expected')
    act=index([x for x in actual['mapping'] if x.get('role')!='decoration'],'actual')
    for key in sorted(set(exp)-set(act)): issues.append('missing scientific element: '+key)
    for key in sorted(set(act)-set(exp)): issues.append('unsupported scientific element: '+key)
    relations={x['id'] for x in expected['relations']}
    for key in sorted(set(exp)&set(act)):
        a,b=exp[key],act[key]
        fields=('source','target','relation','condition','uncertain','source_port','target_port') if key in relations else ('label','compartment','condition')
        for field in fields:
            if field in a and a[field]!=b.get(field): issues.append(f'{key}: {field}: expected {a[field]!r}, actual {b.get(field)!r}')
        if not a.get('source_locator'): issues.append(key+': expected graph lacks primary-source locator')
        if not b.get('evidence'): issues.append(key+': missing evidence mapping')
        for eid in b.get('evidence',[]):
            if eid not in actual.get('sources',{}): issues.append(key+': unknown evidence '+str(eid))
    return {'status':'failed' if issues else 'passed','issues':issues,'expected_elements':len(exp),'actual_elements':len(act),'scope':'source-extraction vs composition consistency','not_checked':['truth of source extraction','actual visible geometry','visual quality','actual source file availability']}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--expected',required=True);p.add_argument('--actual',required=True);p.add_argument('--out',required=True);a=p.parse_args()
    try:r=check(json.loads(Path(a.expected).read_text(encoding='utf-8-sig')),json.loads(Path(a.actual).read_text(encoding='utf-8-sig')))
    except Exception as e:r={'status':'failed','issues':[str(e)]}
    Path(a.out).parent.mkdir(parents=True,exist_ok=True);Path(a.out).write_text(json.dumps(r,indent=2,ensure_ascii=False),encoding='utf-8');print(json.dumps(r,ensure_ascii=False));raise SystemExit(0 if r['status']=='passed' else 2)
