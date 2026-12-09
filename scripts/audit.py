#!/usr/bin/env python3
"""Independent structural and source-record audit. Does not replace visual/scientific review."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import xml.etree.ElementTree as ET


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def audit(svg, manifest=None):
    svg = Path(svg)
    root = ET.parse(svg).getroot()
    elems = list(root.iter())
    ids = [e.get('id') for e in elems if e.get('id')]
    texts = [''.join(e.itertext()) for e in elems if e.tag.rsplit('}', 1)[-1] == 'text']
    images = [e for e in elems if e.tag.rsplit('}', 1)[-1] == 'image']
    problems = []
    if root.tag.rsplit('}', 1)[-1] != 'svg':
        problems.append('not an SVG root')
    if len(ids) != len(set(ids)):
        problems.append('duplicate SVG IDs')
    if not texts:
        problems.append('no live text nodes: inspect converted glyphs/raster content')
    facts = {'live_text_nodes': len(texts), 'raster_images': len(images),
             'width': root.get('width'), 'height': root.get('height'), 'viewBox': root.get('viewBox')}
    if manifest:
        mp = Path(manifest)
        m = json.loads(mp.read_text(encoding='utf-8'))
        if m.get('schema') != 'source-linked-chart-v1':
            raise ValueError('unsupported manifest; use chart.py schema or audit SVG alone')
        src = Path(m['source']['path'])
        if sha(src) != m['source']['sha256']:
            problems.append('source hash mismatch')
        with src.open(encoding='utf-8-sig', newline='') as f:
            records = list(csv.DictReader(f))
        sp = m['spec']['content']
        spec_path = Path(m['spec']['path'])
        if sha(spec_path) != m['spec']['sha256']:
            problems.append('specification hash mismatch')
        if json.loads(spec_path.read_text(encoding='utf-8-sig')) != sp:
            problems.append('embedded specification differs from source specification')
        mappings = m['mapping']
        record_numbers = [item['source_record'] for item in mappings]
        if sorted(record_numbers) != list(range(2, len(records) + 2)):
            problems.append('mapping must cover each source record exactly once')
        for item in mappings:
            gid, record = item['element_id'], item['source_record']
            if gid not in ids:
                problems.append(f'missing mark {gid}')
            if not 2 <= record <= len(records) + 1:
                problems.append(f'out of range record {record}')
                continue
            actual, plotted = records[record - 2], item['plotted']
            for field in item['source_fields']:
                if actual.get(field) != item['raw'].get(field):
                    problems.append(f'{gid}: raw mismatch {field}')
            comparisons = []
            if m['kind'] == 'heatmap':
                comparisons.append(('value', float(actual[sp['value']])))
                xs = list(dict.fromkeys(row[sp['x']] for row in records))
                ys = list(dict.fromkeys(row[sp['y']] for row in records))
                comparisons.extend([('x_index', xs.index(actual[sp['x']])),
                                    ('y_index', ys.index(actual[sp['y']]))])
            else:
                comparisons.append(('y', float(actual[sp['y']])))
                if m['kind'] != 'bar':
                    comparisons.append(('x', float(actual[sp['x']])))
                elif plotted.get('category') != actual[sp['x']]:
                    problems.append(f'{gid}: category mismatch')
                if sp.get('series') and plotted.get('series') != actual[sp['series']]:
                    problems.append(f'{gid}: series mismatch')
                for side in ('low', 'high'):
                    field = sp.get('error') or sp.get('error_' + side)
                    if field:
                        comparisons.append(('error_' + side, float(actual[field])))
            for field, expected in comparisons:
                value = plotted.get(field)
                if value is None or not math.isclose(value, expected, rel_tol=1e-12, abs_tol=1e-12):
                    problems.append(f'{gid}: plotted {field} != source')
        for artifact in m['exports']:
            path = mp.parent / artifact['path']
            if not path.is_file():
                problems.append(f'missing export {path.name}')
            elif sha(path) != artifact['sha256']:
                problems.append(f'export hash mismatch {path.name}')
        svg_exports = [e for e in m['exports'] if e['format'] == 'svg']
        if len(svg_exports) != 1 or sha(svg) != svg_exports[0]['sha256']:
            problems.append('audited SVG does not match manifest SVG export')
        if images:
            problems.append('chart contains raster image; inspect editability')
        facts['mapped_records'] = len(mappings)
    return {'status': 'failed' if problems else 'passed', 'scope': 'structure-and-source-records-only',
            'checks': facts, 'problems': problems,
            'not_checked': ['scientific interpretation', 'visual overlap and glyph appearance',
                            'SVG path coordinates vs axis transforms', 'PDF font embedding and vector content',
                            'journal-specific color profile']}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--svg', required=True)
    p.add_argument('--manifest')
    p.add_argument('--out', required=True)
    a = p.parse_args()
    try:
        report = audit(a.svg, a.manifest)
    except Exception as exc:
        report = {'status': 'failed', 'problems': [f'{type(exc).__name__}: {exc}']}
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(report, ensure_ascii=False))
    raise SystemExit(0 if report['status'] == 'passed' else 2)


if __name__ == '__main__':
    main()
