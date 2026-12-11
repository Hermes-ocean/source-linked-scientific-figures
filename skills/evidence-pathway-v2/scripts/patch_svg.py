"""Preserve SVG objects while applying explicit attribute/text patches with a change ledger."""
import argparse, copy, hashlib, json
from pathlib import Path
import xml.etree.ElementTree as E
E.register_namespace('', 'http://www.w3.org/2000/svg')
def digest(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def patch(source, edits, output, log):
    source,output,log=map(Path,(source,output,log))
    if len({p.resolve() for p in (source,output,log)})!=3: raise ValueError('Source, output and log must be distinct')
    parser=E.XMLParser(target=E.TreeBuilder(insert_comments=True))
    tree=E.parse(source,parser=parser); before=copy.deepcopy(tree.getroot())
    nodes=list(tree.getroot().iter()); old=list(before.iter()); byid={}
    for n in nodes:
        if n.get('id'):
            if n.get('id') in byid: raise ValueError('Duplicate ID')
            byid[n.get('id')]=n
    changes=[]; touched=set()
    for op in edits:
        if not op.get('reason'): raise ValueError('Patch requires reason')
        if op['id'] not in byid: raise ValueError('Unknown target ID '+op['id'])
        n=byid[op['id']]; touched.add(op['id'])
        for k,v in op.get('attributes',{}).items():
            if k=='id': raise ValueError('Do not mutate IDs')
            if k.lower().startswith('on') or 'href' in k: raise ValueError('Executable/external references unsupported')
            changes.append({'id':op['id'],'field':k,'before':n.get(k),'after':str(v),'reason':op['reason']}); n.set(k,str(v))
        if 'text' in op:
            if len(n): raise ValueError('Patch leaf text/tspan ID, not parent mixed content')
            changes.append({'id':op['id'],'field':'text','before':n.text,'after':op['text'],'reason':op['reason']}); n.text=op['text']
    for a,b in zip(old,nodes):
        if a.get('id') not in touched:
            if (a.tag,a.attrib,a.text,a.tail)!=(b.tag,b.attrib,b.text,b.tail): raise AssertionError('Untargeted object changed')
    output.parent.mkdir(parents=True,exist_ok=True); tree.write(output,encoding='utf-8',xml_declaration=True)
    report={'source':str(source),'source_sha256':digest(source),'output':str(output),'output_sha256':digest(output),'untargeted_fields':'unchanged','changes':changes,'limitations':'XML formatting/prefix serialization may differ; inspect rendered original and output.'}
    log.write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8'); return report
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('source','patches','output','log'): p.add_argument(k)
    a=p.parse_args(); print(json.dumps(patch(a.source,json.loads(Path(a.patches).read_text(encoding='utf-8-sig')),a.output,a.log)))
