#!/usr/bin/env python3
"""Render long-form CSV without silent aggregation; emit editable plots and lineage."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import warnings

PALETTE = ['#0072B2', '#D55E00', '#009E73', '#CC79A7', '#E69F00', '#56B4E9', '#000000']


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def render(data, spec_path, out):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    import numpy as np
    import pandas as pd
    from PIL import Image

    spec = json.loads(Path(spec_path).read_text(encoding='utf-8-sig'))
    kind = spec.get('kind')
    if kind not in ('line', 'scatter', 'bar', 'heatmap'):
        raise ValueError('kind must be line, scatter, bar or heatmap; use custom code for other types')
    for key in ('x', 'y', 'xlabel', 'ylabel'):
        if not isinstance(spec.get(key), str) or not spec[key].strip():
            raise ValueError(f'{key} must be a nonempty string')
    # Retain original lexical values for provenance and group identity.
    df = pd.read_csv(data, dtype=str, keep_default_na=False, encoding='utf-8-sig')
    if df.empty:
        raise ValueError('input table is empty')
    x, y, series = spec['x'], spec['y'], spec.get('series')
    err = spec.get('error')
    elo, ehi = spec.get('error_low'), spec.get('error_high')
    if bool(elo) != bool(ehi) or (err and elo):
        raise ValueError('choose error OR both error_low/error_high')
    errors = [err] if err else ([elo, ehi] if elo else [])
    if errors and not spec.get('error_definition'):
        raise ValueError('error_definition is required with error bars')
    fields = [x, y] + ([series] if series else []) + errors
    if kind == 'heatmap':
        if series or errors or any(spec.get(k, 'linear') != 'linear' for k in ('xscale', 'yscale')):
            raise ValueError('heatmap does not support series, error bars or log axes')
        if not spec.get('value') or not spec.get('colorbar_label'):
            raise ValueError('heatmap requires value and colorbar_label')
        fields += [spec['value']]
    for field in fields:
        if field not in df:
            raise ValueError(f'missing column: {field}')
        if df[field].str.strip().eq('').any():
            raise ValueError(f'blank value in {field}; supply an explicit missing-data policy')
    raw = df.copy()
    numeric = ([spec['value']] if kind == 'heatmap' else ([y] + ([x] if kind != 'bar' else []) + errors))
    for field in dict.fromkeys(numeric):
        df[field] = pd.to_numeric(df[field], errors='raise')
        if not np.isfinite(df[field].to_numpy(dtype=float)).all():
            raise ValueError(f'nonfinite values in {field}')
    if errors and (df[errors].to_numpy(dtype=float) < 0).any():
        raise ValueError('error deviations cannot be negative')
    style = spec.get('style', {})
    family = style.get('font_family', 'DejaVu Sans')
    font_manager.findfont(font_manager.FontProperties(family=family), fallback_to_default=False)
    plt.rcParams.update({'svg.fonttype': 'none', 'pdf.fonttype': 42,
                         'font.family': family, 'font.size': style.get('font_size', 9),
                         'axes.spines.top': False, 'axes.spines.right': False,
                         'axes.linewidth': .7, 'svg.hashsalt': 'source-linked-figures-v1'})
    width, height = float(spec.get('width_mm', 120)), float(spec.get('height_mm', 90))
    dpi = int(spec.get('dpi', 300))
    if not (20 <= width <= 1000 and 20 <= height <= 1000 and 72 <= dpi <= 2400):
        raise ValueError('invalid canvas size or DPI')
    formats = spec.get('formats', ['svg', 'png', 'pdf'])
    if not formats or any(f not in ('svg', 'png', 'pdf') for f in formats):
        raise ValueError('supported formats: svg, png, pdf')
    if 'svg' not in formats:
        formats = ['svg'] + formats  # Always retain the editable source.
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(width / 25.4, height / 25.4), layout='constrained')
    mappings = []

    def entry(i, gid, values):
        item = {'element_id': gid, 'source_record': int(i) + 2,
                'source_fields': list(dict.fromkeys(fields)),
                'raw': {f: str(raw.at[i, f]) for f in dict.fromkeys(fields)},
                'plotted': values}
        mappings.append(item)

    if kind == 'heatmap':
        if df.duplicated([x, y]).any():
            raise ValueError('duplicate heatmap cells; no automatic aggregation')
        xs, ys = list(dict.fromkeys(df[x])), list(dict.fromkeys(df[y]))
        if len(df) != len(xs) * len(ys):
            raise ValueError('incomplete heatmap grid; use explicit masked cells in custom code')
        values = df[spec['value']].to_numpy(dtype=float)
        lo, hi = spec.get('vmin', float(min(values))), spec.get('vmax', float(max(values)))
        if lo > min(values) or hi < max(values) or lo > hi:
            raise ValueError('color limits clip data or are reversed')
        if lo == hi:
            lo, hi = lo - .5, hi + .5
        norm = matplotlib.colors.Normalize(lo, hi)
        cmap = plt.get_cmap(spec.get('cmap', 'viridis'))
        for i, row in df.iterrows():
            col, r = xs.index(row[x]), ys.index(row[y])
            value = float(row[spec['value']])
            gid = f'mark-r{i + 2}'
            rect = matplotlib.patches.Rectangle((col - .5, r - .5), 1, 1,
                                                 facecolor=cmap(norm(value)), linewidth=0)
            rect.set_gid(gid)
            ax.add_patch(rect)
            entry(i, gid, {'x_index': col, 'y_index': r, 'value': value})
        ax.set(xlim=(-.5, len(xs) - .5), ylim=(len(ys) - .5, -.5))
        ax.set_xticks(range(len(xs)), xs)
        ax.set_yticks(range(len(ys)), ys)
        colorbar = fig.colorbar(matplotlib.cm.ScalarMappable(norm=norm, cmap=cmap), ax=ax,
                               label=spec['colorbar_label'])
        # Matplotlib may rasterize a long colorbar automatically, even in SVG/PDF.
        if colorbar.solids is not None:
            colorbar.solids.set_rasterized(False)
    else:
        for axis, field in [('x', x), ('y', y)]:
            scale = spec.get(axis + 'scale', 'linear')
            if scale not in ('linear', 'log'):
                raise ValueError('only linear and log scales are supported')
            if axis == 'x' and kind == 'bar' and scale != 'linear':
                raise ValueError('categorical bars require linear x axis')
            if kind == 'bar' and axis == 'y' and scale == 'log':
                raise ValueError('log bars require a case-specific explicit baseline')
            if scale == 'log' and (df[field] <= 0).any():
                raise ValueError(f'nonpositive {axis} on logarithmic axis')
            getattr(ax, 'set_' + axis + 'scale')(scale)
        if spec.get('yscale') == 'log' and errors:
            lower = df[y] - df[err or elo]
            if (lower <= 0).any():
                raise ValueError('error interval crosses zero on logarithmic y axis')
        groups = list(dict.fromkeys(df[series])) if series else ['data']
        if 'order' in spec:
            order = spec['order']
            if len(order) != len(groups) or set(order) != set(groups):
                raise ValueError('order must contain each series exactly once')
            groups = order
        colors = style.get('colors', PALETTE)
        if not colors:
            raise ValueError('colors cannot be empty')
        categories = list(dict.fromkeys(df[x])) if kind == 'bar' else []
        if kind == 'bar' and df.duplicated(([series] if series else []) + [x]).any():
            raise ValueError('duplicate group/category; choose explicit summary or raw scatter')
        for g, group in enumerate(groups):
            rows = df[df[series] == group] if series else df
            if kind == 'line':
                if rows[x].duplicated().any():
                    raise ValueError('duplicate x in line series; specify replicate/summary policy')
                rows = rows.sort_values(x, kind='stable')
            color = colors[g % len(colors)]
            xp = [(categories.index(v) + (g - (len(groups) - 1) / 2) * .8 / len(groups))
                  for v in rows[x]] if kind == 'bar' else rows[x].to_numpy(dtype=float)
            yp = rows[y].to_numpy(dtype=float)
            # Individual marks get stable row IDs; connector geometry has a separate ID.
            if kind == 'line':
                line, = ax.plot(xp, yp, color=color, linewidth=style.get('line_width', 1.2),
                                linestyle=['-', '--', '-.', ':'][g % 4], label='_nolegend_')
                line.set_gid(f'connector-s{g}')
            for j, (i, row) in enumerate(rows.iterrows()):
                gid = f'mark-r{i + 2}'
                label = group if j == 0 else '_nolegend_'
                if kind == 'bar':
                    artist = ax.bar([xp[j]], [yp[j]], width=.8 / len(groups), color=color,
                                    edgecolor='white', linewidth=.4, label=label).patches[0]
                else:
                    artist, = ax.plot([xp[j]], [yp[j]], linestyle='none', marker=['o','s','^','D','v','P','X'][g % 7],
                                      color=color, markersize=4, label=label)
                artist.set_gid(gid)
                values = {'x': float(xp[j]), 'y': float(yp[j]), 'series': group,
                          'category': str(row[x]) if kind == 'bar' else None}
                if errors:
                    low, high = float(row[err or elo]), float(row[err or ehi])
                    eb = ax.errorbar([xp[j]], [yp[j]], yerr=[[low], [high]], fmt='none',
                                     ecolor=color, capsize=2, elinewidth=.8)
                    for k, art in enumerate([*eb.lines[1], *eb.lines[2]]):
                        art.set_gid(f'error-r{i + 2}-{k}')
                    values.update(error_low=low, error_high=high)
                entry(i, gid, values)
        if kind == 'bar':
            ax.set_xticks(range(len(categories)), categories)
            if (df[y] >= 0).all():
                ax.set_ylim(bottom=0)
        if series:
            ax.legend(frameon=False)
        for axis, field in [('x', x), ('y', y)]:
            lim = spec.get(axis + 'lim')
            if lim:
                if len(lim) != 2 or lim[0] >= lim[1]:
                    raise ValueError(f'invalid {axis} limits')
                if axis == 'x' and kind == 'bar':
                    vals = np.array([m['plotted']['x'] for m in mappings])
                    # Include the full width of bars when checking categorical limits.
                    left, right = min(vals) - .4 / len(groups), max(vals) + .4 / len(groups)
                else:
                    left, right = float(df[field].min()), float(df[field].max())
                if axis == 'y' and errors:
                    left = min(left, float((df[y] - df[err or elo]).min()))
                    right = max(right, float((df[y] + df[err or ehi]).max()))
                if lim[0] > left or lim[1] < right:
                    raise ValueError(f'{axis} limits would clip values or errors')
                if kind == 'bar' and axis == 'y' and not (lim[0] <= 0 <= lim[1]):
                    raise ValueError('bar limits must include zero')
                if spec.get(axis + 'scale') == 'log' and lim[0] <= 0:
                    raise ValueError('log limits must be positive')
                getattr(ax, 'set_' + axis + 'lim')(lim)
    ax.set_xlabel(spec['xlabel'])
    ax.set_ylabel(spec['ylabel'])
    ax.set_title(spec.get('title', ''))
    if style.get('grid'):
        ax.grid(axis='y', alpha=.2)
        ax.set_axisbelow(True)
    exported = []
    # Missing glyphs must fail, rather than silently exporting square placeholders.
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter('always')
        for fmt in dict.fromkeys(formats):
            path = out / ('figure.' + fmt)
            fig.savefig(path, dpi=dpi, facecolor='white', transparent=False)
            details = {'path': path.name, 'sha256': sha(path), 'format': fmt,
                       'width_mm': width, 'height_mm': height}
            if fmt == 'png':
                with Image.open(path) as im:
                    details.update(pixels=list(im.size), mode=im.mode, dpi=list(im.info.get('dpi', [])))
            exported.append(details)
        glyph_errors = [str(w.message) for w in caught if 'Glyph' in str(w.message) and 'missing' in str(w.message)]
    plt.close(fig)
    if glyph_errors:
        raise ValueError('missing font glyphs; choose a font with coverage: ' + '; '.join(dict.fromkeys(glyph_errors)))
    manifest = {'schema': 'source-linked-chart-v1', 'kind': kind,
                'source': {'path': str(Path(data).resolve()), 'sha256': sha(data)},
                'spec': {'path': str(Path(spec_path).resolve()), 'sha256': sha(spec_path), 'content': spec},
                'mapping': mappings, 'exports': exported,
                'error_definition': spec.get('error_definition'),
                'versions': {'python': sys.version.split()[0], 'matplotlib': matplotlib.__version__,
                             'pandas': pd.__version__, 'numpy': np.__version__},
                'status': 'rendered', 'visual_review': 'not_checked',
                'uncertainty': ['Scientific interpretation, layout and actual font appearance need review.']}
    (out / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
    return {'status': 'rendered', 'directory': str(out), 'marks': len(mappings)}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data', required=True)
    p.add_argument('--spec', required=True)
    p.add_argument('--out', required=True)
    a = p.parse_args()
    try:
        print(json.dumps(render(a.data, a.spec, a.out), ensure_ascii=False))
    except Exception as exc:
        out = Path(a.out)
        out.mkdir(parents=True, exist_ok=True)
        report = {'status': 'failed', 'error': type(exc).__name__, 'message': str(exc)}
        (out / 'failure.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
        print(json.dumps(report, ensure_ascii=False), file=sys.stderr)
        raise SystemExit(2)


if __name__ == '__main__':
    main()
