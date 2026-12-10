"""Audit editable SVG and export real previews; Python 3.9+, optional CairoSVG/Inkscape."""
import argparse
import hashlib
import json
import pathlib
import shutil
import struct
import subprocess
import xml.etree.ElementTree as ET

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('svg', type=pathlib.Path)
    ap.add_argument('--out', type=pathlib.Path, required=True)
    ap.add_argument('--dpi', type=int, default=300)
    a = ap.parse_args()
    if a.dpi <= 0:
        ap.error('dpi must be positive')
    a.out.mkdir(parents=True, exist_ok=True)
    report = {'source': str(a.svg), 'dpi': a.dpi, 'warnings': [], 'exports': {}, 'visual_check': 'not_performed', 'scientific_check': 'not_performed'}
    try:
        raw = a.svg.read_bytes()
        report['sha256'] = hashlib.sha256(raw).hexdigest()
        root = ET.fromstring(raw)
        if root.tag.split('}')[-1] != 'svg':
            raise ValueError('Root element is not SVG')
        ids = [e.get('id') for e in root.iter() if e.get('id')]
        if len(ids) != len(set(ids)):
            raise ValueError('Duplicate SVG IDs')
        texts = [''.join(e.itertext()) for e in root.iter() if e.tag.split('}')[-1] == 'text']
        report.update(objects=len(ids), text_count=len(texts), width=root.get('width'), height=root.get('height'), viewBox=root.get('viewBox'))
        if not texts:
            report['warnings'].append('No live text: inspect editability')
        for e in root.iter():
            tag = e.tag.split('}')[-1]
            if tag in ('image', 'script', 'foreignObject'):
                report['warnings'].append('Inspect non-vector or nonportable element: '+tag)
            for key, value in e.attrib.items():
                if key.split('}')[-1] == 'href' and value.startswith('#') and value[1:] not in ids:
                    raise ValueError('Missing reference '+value)
                if 'url(#' in value:
                    ref = value.split('url(#', 1)[1].split(')', 1)[0]
                    if ref not in ids:
                        raise ValueError('Missing style reference '+ref)
        report['svg_audit'] = 'passed'
        try:
            import cairosvg
            report['renderer'] = 'CairoSVG '+cairosvg.__version__
            for fmt in ('png', 'pdf'):
                dest = a.out / (a.svg.stem+'.'+fmt)
                try:
                    # CSS px use 96 dpi; scale raster only to retain physical size.
                    kwargs = {'url': str(a.svg), 'write_to': str(dest)}
                    if fmt == 'png':
                        kwargs['scale'] = a.dpi/96
                    getattr(cairosvg, 'svg2'+fmt)(**kwargs)
                    report['exports'][fmt] = {'path': dest.name, 'bytes': dest.stat().st_size}
                except Exception as exc:
                    report['exports'][fmt] = {'error': str(exc)}
        except (ImportError, OSError):
            binary = shutil.which('inkscape')
            if not binary:
                raise RuntimeError('Install CairoSVG or Inkscape to export; SVG retained')
            report['renderer'] = subprocess.check_output([binary, '--version'], text=True).strip()
            for fmt in ('png', 'pdf'):
                dest = a.out / (a.svg.stem+'.'+fmt)
                try:
                    subprocess.run([binary, str(a.svg), '--export-filename='+str(dest), '--export-dpi='+str(a.dpi)], check=True, capture_output=True, timeout=90)
                    report['exports'][fmt] = {'path': dest.name, 'bytes': dest.stat().st_size}
                except Exception as exc:
                    report['exports'][fmt] = {'error': str(exc)}
        png = a.out / (a.svg.stem+'.png')
        if 'error' not in report['exports'].get('png', {'error': 'missing'}):
            data = png.read_bytes()
            if data[:8] != b'\x89PNG\r\n\x1a\n':
                raise ValueError('Invalid PNG signature')
            report['exports']['png']['pixels'] = struct.unpack('>II', data[16:24])
        pdf = a.out / (a.svg.stem+'.pdf')
        if 'error' not in report['exports'].get('pdf', {'error': 'missing'}) and not pdf.read_bytes().startswith(b'%PDF-'):
            raise ValueError('Invalid PDF signature')
        report['status'] = 'exported' if all('error' not in report['exports'].get(f, {'error': 'missing'}) for f in ('png','pdf')) else 'partial'
    except Exception as exc:
        report['status'] = 'partial'
        report['error'] = str(exc)
    (a.out / 'export_report.json').write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8')
    print(json.dumps(report, ensure_ascii=False))
    return 0 if report['status'] == 'exported' else 1

if __name__ == '__main__':
    raise SystemExit(main())
