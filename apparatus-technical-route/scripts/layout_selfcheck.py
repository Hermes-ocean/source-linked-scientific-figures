import copy,sys,json,xml.etree.ElementTree as E
from pathlib import Path
import tempfile
root=Path(tempfile.mkdtemp(prefix='diagram-layout-test-'))
skill=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(skill/'scripts'))
from vector import compose,export
from layout_check import audit,inside_segment
out=root/'validation-v3';out.mkdir(exist_ok=True)
s=json.loads((skill/'examples/route.json').read_text())
s['edges'][0].update(source_port='top',via=[[180,150]],color='#0072B2',relation='material',label='aliquot',label_position=[365,125])
s['edges'][1].update(source_port='bottom',via=[[180,430]],color='#D55E00',relation='information',dash='5 3',label='signal',label_position=[365,460])
s['items'][-1]['label']='SYNTHETIC ONLY · blue solid: material · orange dashed: signal · gray: sequence'
s['items'][-1]['font_size']=22
p=out/'scene.json';p.write_text(json.dumps(s),encoding='utf-8');compose(p,out/'scene.svg')
m=json.loads((out/'scene.sources.json').read_text());r=audit(s,m)
assert not r['errors'],r
checks=[]
original=json.loads((skill/'examples/route.json').read_text())
original['edges'][0]['relation']='material'
original['edges'][1]['relation']='information'
op=out/'mixed.json';op.write_text(json.dumps(original));compose(op,out/'mixed.svg')
mr=audit(original,json.loads((out/'mixed.sources.json').read_text()))
assert any('overprinting' in x['problem'] for x in mr['warnings'])
checks.append({'check':'detect ambiguous shared routes with different relation types','status':'passed'})
def ok(name):checks.append({'check':name,'status':'passed'})
ns={'s':'http://www.w3.org/2000/svg'};xml=E.parse(out/'scene.svg')
arrow=xml.find(".//s:marker[@id='split-optical--arrow-marker']/s:path",ns)
assert arrow.get('fill')=='#0072B2';ok('arrowhead uses edge color')
label=xml.find(".//s:g[@id='split-optical']/s:text",ns)
assert float(label.get('x'))==365 and float(label.get('y'))==125;ok('explicit label position retained in real SVG')
bad=copy.deepcopy(s);bad['items'].append({'id':'blocker','kind':'rect','x':310,'y':125,'w':80,'h':50,'role':'scientific'})
r=audit(bad,m);assert any(x.get('other')=='blocker' for x in r['warnings']);ok('unrelated entity crossed by route detected')
bad=copy.deepcopy(s);bad['items'][1]['x']=1300
assert audit(bad,m)['errors'];ok('out-of-canvas entity detected')
bad=copy.deepcopy(s);bad['items'][1]['font_size']=2
assert any('8 pt' in x['problem'] for x in audit(bad,m)['warnings']);ok('unreadable final-size text detected')
assert not inside_segment((0,0),(100,0),(20,0,20,20))
assert inside_segment((0,10),(100,10),(20,0,20,20));ok('border touching distinguished from interior crossing')
# Feedback cycle and inhibition must preserve their direction and terminal type.
cycle=copy.deepcopy(s);cycle['edges'].append({'id':'feedback','from':'integrate','to':'sample','source_port':'top','target_port':'top','via':[[1010,70],[180,70]],'relation':'inhibition','evidence':['demo'],'label':'hypothetical feedback','label_position':[590,85],'uncertain':True})
cp=out/'cycle.json';cp.write_text(json.dumps(cycle),encoding='utf-8');compose(cp,out/'cycle.svg')
xx=E.parse(out/'cycle.svg');g=xx.find(".//s:g[@id='feedback']",ns)
assert g.find('s:line',ns) is not None and g.find('s:path',ns).get('marker-end') is None;ok('cycle uses inhibitory bar rather than activating arrow')
assert export(out/'scene.svg',out,'scene',300)['status']=='rendered';ok('modified colored figure renders to actual PNG and PDF')
report={'version':'3.0.0','scope':'synthetic local checks, not official evaluation','checks':checks,'layout_report':audit(s,m)}
(out/'report.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report,indent=2))
