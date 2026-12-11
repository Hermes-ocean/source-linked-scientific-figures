#!/usr/bin/env python3
"""Evidence-linked native SVG composition and real PNG/PDF export. Python 3.10+."""
import argparse
import copy
import hashlib
import html
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as E

SVG = 'http://www.w3.org/2000/svg'
INK = 'http://www.inkscape.org/namespaces/inkscape'
E.register_namespace('', SVG)
E.register_namespace('inkscape', INK)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save(path, obj):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding='utf-8')


def el(parent, tag, **attrs):
    return E.SubElement(parent, '{' + SVG + '}' + tag,
                        {k.replace('_', '-'): str(v) for k, v in attrs.items() if v is not None})


def num(value):
    result = float(value)
    if not math.isfinite(result):
        raise ValueError('nonfinite geometry')
    return result


def imported(parent, path, prefix, x, y, w, h):
    root = E.parse(path).getroot()
    if root.tag != '{' + SVG + '}svg':
        raise ValueError('import must be SVG')
    ids = [e.get('id') for e in root.iter() if e.get('id')]
    if len(ids) != len(set(ids)):
        raise ValueError('duplicate IDs in imported SVG')
    mapping = {key: prefix + '--' + key for key in ids}
    for e in root.iter():
        if e.tag.rsplit('}', 1)[-1] in ('script', 'foreignObject'):
            raise ValueError('unsupported active SVG content')
        for key, value in list(e.attrib.items()):
            if key.startswith('on'):
                raise ValueError('event handler in imported SVG')
            if key.rsplit('}', 1)[-1] == 'href' and not value.startswith('#'):
                raise ValueError('external or raster href: package/normalize it deliberately')
            if key == 'id':
                value = mapping[value]
            elif value.startswith('#') and value[1:] in mapping:
                value = '#' + mapping[value[1:]]
            value = re.sub(r'url\([\x22\x27]?#([^\x22\x27)]+)[\x22\x27]?\)',
                           lambda m: 'url(#' + mapping.get(m[1], m[1]) + ')', value)
            e.set(key, value)
        if e.tag.rsplit('}', 1)[-1] == 'style' and e.text:
            for old in sorted(mapping, key=len, reverse=True):
                e.text = re.sub(r'#' + re.escape(old) + r'(?![\w-])', '#' + mapping[old], e.text)
    # Nested SVG supplies the original coordinate system and aspect ratio.
    root.set('x', str(x)); root.set('y', str(y))
    root.set('width', str(w)); root.set('height', str(h))
    if not root.get('viewBox'):
        def px(value):
            match = re.fullmatch(r'([0-9.]+)(px|pt|mm|cm|in)?', value or '')
            if not match:
                raise ValueError('import needs viewBox or absolute dimensions')
            return float(match[1]) * {None: 1, 'px': 1, 'pt': 96/72, 'mm': 96/25.4,
                                     'cm': 96/2.54, 'in': 96}[match[2]]
        original = E.parse(path).getroot()
        root.set('viewBox', f'0 0 {px(original.get("width"))} {px(original.get("height"))}')
    if root.get('id') is None:
        root.set('id', prefix + '--source')
    parent.append(root)
    return {'path': str(path), 'sha256': sha(path), 'id_prefix': prefix,
            'live_text_nodes': sum(e.tag == '{' + SVG + '}text' for e in root.iter())}


def compose(spec_path, out):
    spec_path, out = Path(spec_path).resolve(), Path(out)
    s = json.loads(spec_path.read_text(encoding='utf-8-sig'))
    cw, ch = map(num, s.get('canvas', [1200, 700]))
    wm, hm = num(s.get('width_mm', 180)), num(s.get('height_mm', 105))
    if min(cw, ch, wm, hm) <= 0:
        raise ValueError('canvas dimensions must be positive')
    if not math.isclose(cw/ch, wm/hm, rel_tol=.005):
        raise ValueError('physical size and viewBox aspect ratios disagree')
    root = E.Element('{' + SVG + '}svg', {'width': f'{wm}mm', 'height': f'{hm}mm',
                     'viewBox': f'0 0 {cw} {ch}', 'version': '1.1'})
    el(root, 'title').text = s.get('title', 'Scientific diagram')
    defs = el(root, 'defs')
    for name, d in [('activation', 'M0,0 L9,4.5 L0,9 z'),
                    ('inhibition', 'M8,0 L8,9')]:
        marker = el(defs, 'marker', id='ga-marker-' + name, viewBox='0 0 10 10',
                    refX=9, refY=4.5, markerWidth=10, markerHeight=10,
                    orient='auto', markerUnits='userSpaceOnUse')
        el(marker, 'path', d=d, fill='#334155' if name == 'activation' else 'none',
           stroke='#334155', stroke_width=1.8)
    background = el(root, 'g', id='ga-background')
    el(background, 'rect', x=0, y=0, width=cw, height=ch, fill='white')
    base = el(root, 'g', id='ga-scene', font_family=s.get('font_family', 'DejaVu Sans, sans-serif'))
    groups = {'': base}
    ids = {'ga-background', 'ga-scene', 'ga-marker-activation', 'ga-marker-inhibition'}
    boxes, entries, warnings = {}, [], []
    sources = copy.deepcopy(s.get('sources', {}))
    for key, source in sources.items():
        if source.get('path'):
            path = Path(source['path'])
            if not path.is_absolute():
                path = spec_path.parent / path
            if not path.is_file():
                raise ValueError('missing evidence file: ' + str(path))
            source.update(path=str(path.resolve()), sha256=sha(path))
        elif not source.get('locator'):
            raise ValueError('source needs a file or a precise locator: ' + key)
        else:
            warnings.append(f'{key}: source not file-hashed; verify actual supplied text/locator')

    def identity(item):
        gid = item['id']
        if not re.fullmatch(r'[A-Za-z_][A-Za-z0-9_.-]*', gid) or gid in ids:
            raise ValueError('invalid/duplicate id: ' + str(gid))
        ids.add(gid)
        evidence = item.get('evidence', [])
        if not isinstance(evidence, list) or any(v not in sources for v in evidence):
            raise ValueError('unknown evidence ID: ' + gid)
        if item.get('role') != 'decoration' and not evidence:
            raise ValueError('scientific item lacks evidence: ' + gid)
        entry = {'element_id': gid, 'kind': item.get('kind', 'relation'), 'evidence': evidence,
                 'role': item.get('role', 'scientific'), 'label': item.get('label'), 'compartment': item.get('compartment'), 'condition': item.get('condition')}
        entries.append(entry)
        return gid, entry

    for item in s.get('items', []):
        gid, entry = identity(item)
        parent = item.get('parent', '')
        if parent not in groups:
            raise ValueError('parent must refer to an earlier group: ' + parent)
        g = el(groups[parent], 'g', id=gid)
        g.set('{' + INK + '}label', item.get('label', gid).replace('\n', ' '))
        kind = item['kind']
        if kind == 'group':
            groups[gid] = g
            continue
        x, y = num(item.get('x', 0)), num(item.get('y', 0))
        w, h = num(item.get('w', 0)), num(item.get('h', 0))
        if kind in ('rect', 'ellipse', 'svg'):
            if min(w, h) <= 0:
                raise ValueError('positive box required: ' + gid)
            if x < 0 or y < 0 or x+w > cw or y+h > ch:
                warnings.append(gid + ': box outside canvas')
        stroke, fill = item.get('stroke', '#334155'), item.get('fill', '#EFF6FF')
        if kind == 'rect':
            el(g, 'rect', x=x, y=y, width=w, height=h, rx=item.get('rx', 12),
               fill=fill, stroke=stroke, stroke_width=item.get('line_width', 2))
        elif kind == 'ellipse':
            el(g, 'ellipse', cx=x+w/2, cy=y+h/2, rx=w/2, ry=h/2,
               fill=fill, stroke=stroke, stroke_width=item.get('line_width', 2))
        elif kind == 'path':
            el(g, 'path', d=item['d'], fill=item.get('fill', 'none'), stroke=stroke,
               stroke_width=item.get('line_width', 2))
        elif kind == 'svg':
            path = Path(item['path'])
            if not path.is_absolute():
                path = spec_path.parent / path
            entry['import'] = imported(g, path.resolve(), gid, x, y, w, h)
        elif kind != 'text':
            raise ValueError('unsupported item kind: ' + kind)
        if kind in ('rect', 'ellipse'):
            boxes[gid] = (x, y, w, h, kind)
        if kind in ('rect', 'ellipse', 'text') and item.get('label'):
            size = num(item.get('font_size', 26))
            if size <= 0:
                raise ValueError('font_size must be positive')
            final_pt = size * wm/cw * 72/25.4
            if final_pt < 7:
                warnings.append(f'{gid}: final text {final_pt:.1f} pt < 7 pt')
            lines = item['label'].split('\n')
            if kind != 'text':
                if max(map(len, lines))*size*.58 > w-20 or len(lines)*size*1.22 > h-12:
                    warnings.append(gid + ': estimated label overflow; inspect actual font metrics')
                tx, ty, anchor = x+w/2, y+h/2-(len(lines)-1)*size*.61+size*.34, 'middle'
            else:
                tx, ty, anchor = x, y, item.get('anchor', 'start')
            t = el(g, 'text', x=tx, y=ty, font_size=size, text_anchor=anchor,
                   fill=item.get('text_color', '#0F172A'), font_weight=item.get('font_weight', 'normal'))
            for index, line in enumerate(lines):
                el(t, 'tspan', x=tx, dy=0 if index == 0 else size*1.22).text = line

    def border(box, toward):
        x, y, w, h, kind = box
        cx, cy = x+w/2, y+h/2
        dx, dy = toward[0]-cx, toward[1]-cy
        if dx == dy == 0:
            raise ValueError('coincident edge endpoints')
        if kind == 'ellipse':
            t = 1/math.sqrt((dx/(w/2))**2+(dy/(h/2))**2)
        else:
            t = min(w/2/abs(dx) if dx else math.inf, h/2/abs(dy) if dy else math.inf)
        return [cx+t*dx, cy+t*dy]

    for edge in s.get('edges', []):
        gid, entry = identity(edge)
        if edge['from'] not in boxes or edge['to'] not in boxes:
            raise ValueError('edge requires box/ellipse endpoints: ' + gid)
        a, b = boxes[edge['from']], boxes[edge['to']]
        ca, cb = [a[0]+a[2]/2, a[1]+a[3]/2], [b[0]+b[2]/2, b[1]+b[3]/2]
        via = [[num(x), num(y)] for x, y in edge.get('via', [])]
        def port(box, name, toward):
            if name is None:
                return border(box, toward)
            x, y, w, h, _ = box
            options = {'left':[x,y+h/2], 'right':[x+w,y+h/2],
                       'top':[x+w/2,y], 'bottom':[x+w/2,y+h]}
            if name not in options:
                raise ValueError('port must be left/right/top/bottom')
            return options[name]
        points = [port(a, edge.get('source_port'), via[0] if via else cb)] + via + [port(b, edge.get('target_port'), via[-1] if via else ca)]
        relation = edge.get('relation', 'flow')
        if relation not in ('activation', 'inhibition', 'transport', 'flow', 'association', 'material', 'energy', 'information', 'sequence'):
            raise ValueError('unknown relation: ' + relation)
        g = el(base, 'g', id=gid)
        marker = None
        if relation not in ('association', 'inhibition'):
            marker_id = gid + '--arrow-marker'
            if marker_id in ids:
                raise ValueError('marker ID collision: ' + marker_id)
            ids.add(marker_id)
            mark = el(defs, 'marker', id=marker_id, viewBox='0 0 10 10', refX=9, refY=4.5,
                      markerWidth=10, markerHeight=10, orient='auto', markerUnits='userSpaceOnUse')
            el(mark, 'path', d='M0,0 L9,4.5 L0,9 z', fill=edge.get('color', '#334155'))
            marker = 'url(#' + marker_id + ')' 
        terminal = None
        if relation == 'inhibition':
            dx, dy = points[-1][0]-points[-2][0], points[-1][1]-points[-2][1]
            length = math.hypot(dx, dy)
            if length <= 12:
                raise ValueError('inhibition connector too short; increase spacing or route via points')
            ux, uy = dx/length, dy/length
            points[-1] = [points[-1][0]-10*ux, points[-1][1]-10*uy]
            bx, by = points[-1]
            terminal = [bx-9*uy, by+9*ux, bx+9*uy, by-9*ux]
        el(g, 'path', d='M'+' L'.join(f'{x:g},{y:g}' for x, y in points), fill='none',
           stroke=edge.get('color', '#334155'), stroke_width=2.3, marker_end=marker,
           stroke_dasharray='8 5' if edge.get('uncertain') else edge.get('dash'))
        if terminal:
            el(g, 'line', x1=terminal[0], y1=terminal[1], x2=terminal[2], y2=terminal[3],
               stroke=edge.get('color', '#334155'), stroke_width=2.8)
        entry.update(source=edge['from'], target=edge['to'], relation=relation,
                     uncertain=bool(edge.get('uncertain')), source_port=edge.get('source_port'), target_port=edge.get('target_port'), points=points)
        if edge.get('label'):
            if edge.get('label_position') is not None:
                lx, ly = map(num, edge['label_position'])
            else:
                start, end = max(zip(points, points[1:]), key=lambda ab: math.dist(*ab))
                lx, ly = (start[0]+end[0])/2, (start[1]+end[1])/2-12
            el(g, 'text', x=lx, y=ly, text_anchor='middle', font_size=edge.get('font_size',23),
               fill='#334155').text = edge['label']
        # Connectors are above shapes but terminate at their borders. Review crossings.
    out.parent.mkdir(parents=True, exist_ok=True)
    E.ElementTree(root).write(out, encoding='utf-8', xml_declaration=True)
    report = {'schema': 'evidence-linked-scene-v1', 'case_id': s.get('case_id'),
              'spec': {'path': str(spec_path), 'sha256': sha(spec_path)},
              'svg': {'path': out.name, 'sha256': sha(out)}, 'sources': sources,
              'mapping': entries, 'warnings': warnings, 'status': 'composed',
              'not_checked': ['scientific support', 'rendered appearance', 'export requirements']}
    save(out.with_suffix('.sources.json'), report)
    return {'status': 'composed', 'svg': str(out), 'elements': len(entries), 'warnings': warnings}


def export(svg, out, stem, dpi):
    svg, out = Path(svg).resolve(), Path(out)
    if not 72 <= dpi <= 2400 or Path(stem).name != stem:
        raise ValueError('invalid DPI or stem')
    if E.parse(svg).getroot().tag != '{' + SVG + '}svg':
        raise ValueError('input is not an SVG document')
    out.mkdir(parents=True, exist_ok=True)
    record = {'source': {'path': str(svg), 'sha256': sha(svg)}, 'requested_dpi': dpi,
              'exports': [], 'visual_review': 'not_checked', 'status': 'partial'}
    inkscape = shutil.which('inkscape')
    for fmt in ('png', 'pdf'):
        dest = out / (stem + '.' + fmt)
        item = {'format': fmt, 'path': dest.name, 'status': 'failed', 'errors': []}
        try:
            if not inkscape:
                raise RuntimeError('inkscape not installed')
            result = subprocess.run([inkscape, str(svg), '--export-type='+fmt,
                                     '--export-filename='+str(dest), '--export-dpi='+str(dpi)],
                                    check=True, capture_output=True, text=True, timeout=90)
            if not dest.is_file():
                raise RuntimeError('renderer did not create output')
            item.update(status='rendered', engine='inkscape', log=result.stderr[-2000:])
        except Exception as exc:
            item['errors'].append(str(exc))
            try:
                import cairosvg
                if fmt == 'png':
                    cairosvg.svg2png(url=str(svg), write_to=str(dest), dpi=96, scale=dpi/96)
                else:
                    # PDF physical units use 96 CSS px/in, independent of raster target DPI.
                    cairosvg.svg2pdf(url=str(svg), write_to=str(dest), dpi=96)
                item.update(status='rendered', engine='CairoSVG', engine_version=cairosvg.__version__)
            except Exception as fallback:
                item['errors'].append(str(fallback))
                try:
                    browser_export(svg, dest, fmt, dpi)
                    item.update(status='rendered', engine='Playwright-Chromium')
                except Exception as browser_error:
                    item['errors'].append(str(browser_error))
        if item['status'] == 'rendered':
            if fmt == 'png':
                try:
                    from PIL import Image
                    with Image.open(dest) as im:
                        im.load()
                        im.save(dest, dpi=(dpi, dpi))
                        item.update(pixels=list(im.size), color_mode=im.mode)
                    with Image.open(dest) as im:
                        item['actual_dpi'] = list(im.info.get('dpi', []))
                except Exception as exc:
                    item['errors'].append('PNG DPI/inspection: ' + str(exc))
                    item['metadata_check'] = 'not_checked'
            if fmt == 'pdf' and not dest.read_bytes().startswith(b'%PDF-'):
                item['status'] = 'failed'
                item['errors'].append('not a real PDF')
            item['sha256'] = sha(dest)
        record['exports'].append(item)
    if all(x['status'] == 'rendered' for x in record['exports']):
        record['status'] = 'rendered'
    save(out / (stem + '.exports.json'), record)
    return record


def browser_export(svg, dest, fmt, dpi):
    """Last fallback using an installed real Chromium renderer; no raster PDF wrapper."""
    from playwright.sync_api import sync_playwright
    executable = os.environ.get('SVG_BROWSER_EXECUTABLE')
    if not executable:
        executable = next((shutil.which(x) for x in ('chromium', 'chromium-browser',
                           'google-chrome', 'microsoft-edge') if shutil.which(x)), None)
    if not executable and os.name == 'nt':
        for prefix in (os.environ.get('PROGRAMFILES', ''), os.environ.get('PROGRAMFILES(X86)', '')):
            for suffix in ('Microsoft/Edge/Application/msedge.exe', 'Google/Chrome/Application/chrome.exe'):
                candidate = Path(prefix) / suffix
                if candidate.is_file():
                    executable = str(candidate)
                    break
    with sync_playwright() as pw:
        options = {'headless': True}
        if executable:
            options['executable_path'] = executable
        browser = pw.chromium.launch(**options)
        try:
            page = browser.new_page(device_scale_factor=dpi/96)
            # Wrap SVG in HTML: a standalone XML SVG has no HTML head for print CSS.
            markup = E.tostring(E.parse(svg).getroot(), encoding='unicode')
            page.set_content('<!doctype html><html><head><base href="' +
                             html.escape(svg.parent.as_uri() + '/', quote=True) +
                             '"><style>html,body{margin:0;padding:0;background:white}'
                             'svg{display:block}</style></head><body>' + markup + '</body></html>',
                             wait_until='load')
            page.evaluate('document.fonts.ready')
            size = page.locator('svg').first.bounding_box()
            if not size or min(size['width'], size['height']) <= 0:
                raise ValueError('SVG has no rendered extent')
            page.set_viewport_size({'width': math.ceil(size['width']), 'height': math.ceil(size['height'])})
            if fmt == 'png':
                page.locator('svg').first.screenshot(path=str(dest), animations='disabled')
            else:
                page.pdf(path=str(dest), width=f'{size["width"]}px', height=f'{size["height"]}px',
                         print_background=True, margin={'top':'0','bottom':'0','left':'0','right':'0'})
        finally:
            browser.close()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest='command', required=True)
    c = sub.add_parser('compose'); c.add_argument('--spec', required=True); c.add_argument('--out', required=True)
    e = sub.add_parser('export'); e.add_argument('--svg', required=True); e.add_argument('--out', required=True)
    e.add_argument('--stem', default='abstract'); e.add_argument('--dpi', type=int, default=300)
    a = p.parse_args()
    try:
        report = compose(a.spec, a.out) if a.command == 'compose' else export(a.svg, a.out, a.stem, a.dpi)
        print(json.dumps(report, ensure_ascii=False))
        if report['status'] == 'partial':
            sys.exit(2)
    except Exception as exc:
        print(json.dumps({'status': 'failed', 'error': str(exc)}, ensure_ascii=False), file=sys.stderr)
        sys.exit(2)


if __name__ == '__main__':
    main()
