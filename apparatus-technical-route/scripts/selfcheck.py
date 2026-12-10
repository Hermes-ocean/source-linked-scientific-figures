"""Local synthetic forward checks, not official-case results or benchmark scores."""
import copy
import importlib.util
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as E

import tempfile
SKILL = Path(__file__).resolve().parent.parent
ROOT = Path(tempfile.mkdtemp(prefix='diagram-selfcheck-'))
OUT = ROOT/'validation'
OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(SKILL/'scripts'))
from vector import compose, export, sha
from chart import render
from audit import audit
from svg_edit import edit

checks = []
def check(name, func):
    try:
        func()
        checks.append({'check':name,'status':'passed'})
    except Exception as exc:
        checks.append({'check':name,'status':'failed','error':str(exc)})

def expect_fail(fn):
    try:
        fn()
    except (ValueError, KeyError):
        return
    raise AssertionError('invalid input was accepted')

def deterministic():
    compose(SKILL/'examples/route.json',OUT/'abstract.svg')
    compose(SKILL/'examples/route.json',OUT/'repeat.svg')
    assert sha(OUT/'abstract.svg') == sha(OUT/'repeat.svg')
    assert audit(OUT/'abstract.svg')['status']=='passed'
    assert audit(OUT/'abstract.svg')['checks']['live_text_nodes'] >= 6
check('deterministic editable vector composition', deterministic)

def missing_evidence():
    s=json.loads((SKILL/'examples/route.json').read_text())
    s['edges'][0]['evidence']=['absent']
    (OUT/'bad-scene.json').write_text(json.dumps(s))
    expect_fail(lambda:compose(OUT/'bad-scene.json',OUT/'bad.svg'))
check('reject unknown scientific evidence IDs',missing_evidence)

def patches():
    before=sha(OUT/'abstract.svg')
    (OUT/'patch.json').write_text(json.dumps([{'id':'sample','attributes':{'fill':'#E8F7F0'},'reason':'synthetic style edit'}]))
    r=edit(OUT/'abstract.svg',OUT/'patch.json',OUT/'revised.svg',OUT/'changes.json')
    assert r['untargeted_xml_fields']=='unchanged'
    assert sha(OUT/'abstract.svg')==before
    assert sha(OUT/'abstract.svg')!=sha(OUT/'revised.svg')
    expect_fail(lambda:edit(OUT/'abstract.svg',OUT/'patch.json',OUT/'abstract.svg',OUT/'bad-log.json'))
check('source-preserving patch and source-overwrite refusal',patches)

def chart():
    render(SKILL/'examples/measurements.csv',SKILL/'examples/chart.json',OUT/'chart')
    r=audit(OUT/'chart/figure.svg',OUT/'chart/manifest.json')
    assert r['status']=='passed',r
    assert r['checks']['mapped_records']==6
check('real CSV to editable chart, PNG/PDF and independent row audit',chart)

def corrupt_manifest():
    m=json.loads((OUT/'chart/manifest.json').read_text())
    m['mapping'][0]['plotted']['y']+=999
    (OUT/'chart/tampered.json').write_text(json.dumps(m))
    assert audit(OUT/'chart/figure.svg',OUT/'chart/tampered.json')['status']=='failed'
check('independent audit detects wrong plotted value',corrupt_manifest)

def invalid_data():
    (OUT/'bad.csv').write_text('time,response,condition\n0,NaN,A\n')
    spec={'kind':'line','x':'time','y':'response','xlabel':'Time','ylabel':'Response'}
    (OUT/'bad-chart.json').write_text(json.dumps(spec))
    expect_fail(lambda:render(OUT/'bad.csv',OUT/'bad-chart.json',OUT/'bad-chart'))
check('reject nonfinite chart data',invalid_data)

def inline():
    s={'canvas':[1200,700],'width_mm':180,'height_mm':105,'sources':{
       'chart':{'path':str(SKILL/'examples/measurements.csv'),'locator':'Synthetic CSV records 2–7'}},
       'items':[{'id':'result-panel','kind':'svg','path':str(OUT/'chart/figure.svg'),
       'x':150,'y':50,'w':900,'h':600,'evidence':['chart']}]}
    (OUT/'inline.json').write_text(json.dumps(s))
    compose(OUT/'inline.json',OUT/'inline.svg')
    assert audit(OUT/'inline.svg')['status']=='passed'
    root=E.parse(OUT/'inline.svg').getroot()
    ids=[e.get('id') for e in root.iter() if e.get('id')]
    assert len(ids)==len(set(ids)) and any(x.startswith('result-panel--mark-') for x in ids)
check('native chart composition keeps live text and namespaced data marks',inline)

def exports():
    import pymupdf as fitz
    from PIL import Image
    r=export(OUT/'abstract.svg',OUT,'abstract',300)
    assert r['status']=='rendered',r
    with Image.open(OUT/'abstract.png') as im:
        assert abs(im.width-180/25.4*300)<5
        assert abs(im.height-90/25.4*300)<5
        assert abs(im.info['dpi'][0]-300)<1
    with fitz.open(OUT/'abstract.pdf') as doc:
        assert len(doc)==1
        assert abs(doc[0].rect.width-180/25.4*72)<1
        assert abs(doc[0].rect.height-90/25.4*72)<1
        assert not doc[0].get_images(), 'PDF should retain vector artwork'
        assert 'Prepared sample' in doc[0].get_text()
        doc[0].get_pixmap(dpi=150).save(OUT/'pdf-preview.png')
check('real 300 DPI PNG and single-page vector/text PDF at physical dimensions',exports)

def semantics():
    from semantic_check import check as semantic_check
    expected=json.loads((SKILL/'examples/expected-graph.json').read_text())
    actual=json.loads((OUT/'abstract.sources.json').read_text())
    assert semantic_check(expected,actual)['status']=='passed'
    for field,value in [('source','mass'),('relation','inhibition'),('condition','wrong')]:
        corrupted=copy.deepcopy(actual)
        next(x for x in corrupted['mapping'] if x['element_id']=='split-optical')[field]=value
        assert semantic_check(expected,corrupted)['status']=='failed'
    corrupted=copy.deepcopy(actual)
    corrupted['mapping']=[x for x in corrupted['mapping'] if x['element_id']!='mass']
    assert semantic_check(expected,corrupted)['status']=='failed'
check('detect reversed source, wrong relation, condition and missing entity',semantics)

def ports():
    s=json.loads((SKILL/'examples/route.json').read_text())
    s['edges'][0].update(source_port='top',target_port='bottom')
    (OUT/'ports.json').write_text(json.dumps(s))
    compose(OUT/'ports.json',OUT/'ports.svg')
    m=json.loads((OUT/'ports.sources.json').read_text())
    edge=next(e for e in m['mapping'] if e['element_id']=='split-optical')
    assert edge['points'][0]==[180,240] and edge['points'][-1]==[590,200]
    s['edges'][0]['source_port']='invalid'
    (OUT/'invalid-port.json').write_text(json.dumps(s))
    expect_fail(lambda:compose(OUT/'invalid-port.json',OUT/'invalid-port.svg'))
check('explicit apparatus ports attach to correct border and reject unknown port',ports)

files=list(SKILL.rglob('*'))
files=[p for p in files if p.is_file() and '__pycache__' not in p.parts]
def package():
    assert len(files)<=50
    assert sum(p.stat().st_size for p in files)<=2_000_000
    for p in files:
        assert not p.is_symlink() and p.stat().st_size<=500_000
        t=p.read_text(encoding='utf-8')
        assert ('asp' + '_') not in t and ('D:' + chr(92) + 'skill') not in t
check('portable UTF-8 package, size limits and no embedded token/local author path',package)
report={'scope':'local synthetic checks only; no official-case performance claim', 'checks':checks}
(ROOT/'validation-report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps(report,indent=2))
sys.exit(1 if any(x['status']=='failed' for x in checks) else 0)

