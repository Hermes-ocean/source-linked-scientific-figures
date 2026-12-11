"""Synthetic behavioral checks, never official results. Writes only to chosen output directory."""
import argparse, copy, json
from pathlib import Path
import xml.etree.ElementTree as E
from scene import compose, check, read
from patch_svg import patch, digest
def run(out):
    out=Path(out); out.mkdir(parents=True,exist_ok=True)
    scene=read(Path(__file__).resolve().parent.parent/'examples/branch.json')
    passed=[]
    def reject(name,fn):
        try: fn()
        except (ValueError,KeyError): passed.append(name); return
        raise AssertionError(name+' did not reject invalid input')
    report=compose(scene,out/'branch.svg'); assert not report['warnings']; passed.append('branch and feedback compose without geometric warnings')
    compose(scene,out/'repeat.svg'); assert digest(out/'branch.svg')==digest(out/'repeat.svg'); passed.append('deterministic SVG')
    root=E.parse(out/'branch.svg').getroot(); groups={e.get('id'):e for e in root.iter() if e.get('id')}
    assert any(e.tag.endswith('line') for e in groups['inhibit']); assert any(e.tag.endswith('polygon') for e in groups['activate'])
    assert not any(e.tag.endswith('polygon') for e in groups['associate']); passed.append('activation inhibition association distinct geometry')
    bad=copy.deepcopy(scene); bad['edges'][0]['evidence']=['missing']; reject('missing evidence rejected',lambda:check(bad))
    bad2=copy.deepcopy(scene); bad2['edges'][0]['target']='missing'; reject('dangling endpoint rejected',lambda:check(bad2))
    bad3=copy.deepcopy(scene); bad3['nodes'][1]['id']='A'; reject('duplicate identity rejected',lambda:check(bad3))
    bad4=copy.deepcopy(scene); bad4['edges'][0]['kind']='phosphorylation'; reject('unlabeled modification rejected',lambda:check(bad4))
    before=digest(out/'branch.svg')
    r=patch(out/'branch.svg',[{'id':'inhibit','attributes':{'opacity':'0.7'},'reason':'Synthetic targeted edit'}],out/'edited.svg',out/'changes.json')
    assert digest(out/'branch.svg')==before and r['untargeted_fields']=='unchanged'; passed.append('immutable original and untouched-field preservation')
    reject('source overwrite rejected',lambda:patch(out/'branch.svg',[],out/'branch.svg',out/'bad.json'))
    reject('unknown patch target rejected',lambda:patch(out/'branch.svg',[{'id':'absent','text':'x','reason':'test'}],out/'bad.svg',out/'bad.json'))
    # XML escapes are part of scientific label fidelity.
    escaped=copy.deepcopy(scene); escaped['nodes'][0]['label']='A & B < C'; compose(escaped,out/'escaped.svg'); E.parse(out/'escaped.svg'); passed.append('special character labels survive XML parsing')
    # Additional relation semantics and cross-compartment paths.
    multi=copy.deepcopy(scene); multi['compartments'][0]['w']=400
    multi['compartments'].append({'id':'nucleus','label':'Nucleus (synthetic)','x':445,'y':20,'w':435,'h':390})
    multi['edges'][0].update(kind='transport',label='transport',label_at=[340,125]); compose(multi,out/'transport.svg'); passed.append('cross-compartment labeled transport')
    (out/'tests.json').write_text(json.dumps({'passed':passed,'count':len(passed),'scope':'synthetic functional checks, not scientific or official grading'},indent=2),encoding='utf-8')
    print(json.dumps(passed))
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('out'); run(p.parse_args().out)
