#!/usr/bin/env python3
"""Apply ID-targeted presentation/text patches, retaining the original SVG structure."""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import xml.etree.ElementTree as ET


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def edit(source, patches, output, log):
    parser = ET.XMLParser(target=ET.TreeBuilder(insert_comments=True))
    tree = ET.parse(source, parser=parser)
    root = tree.getroot()
    ET.register_namespace('', 'http://www.w3.org/2000/svg')
    ET.register_namespace('xlink', 'http://www.w3.org/1999/xlink')
    before = copy.deepcopy(root)
    all_ids = [e.get('id') for e in root.iter() if e.get('id')]
    if len(all_ids) != len(set(all_ids)):
        raise ValueError('source has duplicate IDs; resolve ambiguity explicitly first')
    by_id = {e.get('id'): e for e in root.iter() if e.get('id')}
    plan = json.loads(Path(patches).read_text(encoding='utf-8-sig'))
    if not isinstance(plan, list):
        raise ValueError('patch file must be a JSON array')
    changes, allowed_attrs, allowed_text = [], {}, set()
    positions = {id(e): i for i, e in enumerate(root.iter())}
    for patch in plan:
        gid = patch['id']
        if gid not in by_id:
            raise ValueError(f'ID not found: {gid}')
        if not patch.get('reason'):
            raise ValueError('each patch needs reason and optional source locator')
        elem = by_id[gid]
        pos = positions[id(elem)]
        for key, value in patch.get('attributes', {}).items():
            if key == 'id' or key.startswith('on') or key in ('href', '{http://www.w3.org/1999/xlink}href'):
                raise ValueError('ID, event and linked-resource edits need explicit custom processing')
            old = elem.get(key)
            if value is None:
                elem.attrib.pop(key, None)
            else:
                elem.set(key, str(value))
            allowed_attrs.setdefault(pos, set()).add(key)
            changes.append({'id': gid, 'attribute': key, 'old': old, 'new': value,
                            'reason': patch['reason'], 'source': patch.get('source')})
        if 'text' in patch:
            if elem.tag.rsplit('}', 1)[-1] not in ('text', 'tspan') or len(elem):
                raise ValueError('text patch requires leaf text/tspan; preserve nested typography')
            old = elem.text
            elem.text = str(patch['text'])
            allowed_text.add(pos)
            changes.append({'id': gid, 'attribute': 'text', 'old': old, 'new': elem.text,
                            'reason': patch['reason'], 'source': patch.get('source')})
    # Compare every untouched field, including transforms and connector endpoints.
    a, b = list(before.iter()), list(root.iter())
    if len(a) != len(b):
        raise ValueError('unexpected structural modification')
    for i, (old, new) in enumerate(zip(a, b)):
        if old.tag != new.tag or old.tail != new.tail or len(old) != len(new):
            raise ValueError('unexpected topology modification')
        if i not in allowed_text and old.text != new.text:
            raise ValueError('unrequested text modification')
        for key in set(old.attrib) | set(new.attrib):
            if key not in allowed_attrs.get(i, set()) and old.get(key) != new.get(key):
                raise ValueError('unrequested attribute modification')
    output = Path(output)
    if Path(source).resolve() == output.resolve():
        raise ValueError('output must be distinct from source')
    output.parent.mkdir(parents=True, exist_ok=True)
    tree.write(output, encoding='utf-8', xml_declaration=True)
    report = {'status': 'edited', 'source_sha256': sha(source), 'output_sha256': sha(output),
              'changes': changes, 'untargeted_xml_fields': 'unchanged',
              'visual_review': 'not_checked',
              'limits': ['XML formatting/namespace prefixes may be normalized.',
                         'Inherited CSS, layout, scientific validity and rendering require inspection.']}
    Path(log).parent.mkdir(parents=True, exist_ok=True)
    Path(log).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    return report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source', required=True)
    p.add_argument('--patches', required=True)
    p.add_argument('--output', required=True)
    p.add_argument('--log', required=True)
    args = p.parse_args()
    try:
        print(json.dumps(edit(args.source, args.patches, args.output, args.log), ensure_ascii=False))
    except Exception as exc:
        print(json.dumps({'status': 'failed', 'error': str(exc)}, ensure_ascii=False))
        raise SystemExit(2)


if __name__ == '__main__':
    main()
