# From evidence to an editable graphical abstract

## Keep the scientific argument visible

First write a one-sentence argument: “In [system/condition], [method/intervention] establishes [observed result], supporting [bounded conclusion].” Each part needs actual evidence. Separate the question from an established finding. Use this as a selection filter, not necessarily literal text on the page. Rank evidence: primary result > necessary method/context > mechanistic interpretation > decoration. Remove peripheral details to the caption, not qualifiers needed to avoid a false conclusion.

Create a small content table: visual zone, scientific point, element IDs, evidence locator, confidence and required annotation. A four-element narrative need not become four equally sized panels. A source-specific mechanism can dominate the page, with method on the left and an actual quantitative result on the right. A data-only edit should retain its requested scope. Put the result and relevant condition together; “higher” without a comparison or unit is insufficient.

## Geometric and semantic constraints

- Draw compartments before molecules; membrane, cytosol, nucleus and extracellular space must be spatially meaningful. Distinguish experimental treatment arrows from biological activation. Avoid implying binding merely by proximity.
- Plan a reading path and a spare corridor for connectors. Keep long text in short lines at readable physical size. A shape label should identify an entity/action; a caption should explain evidence and scope.
- Use orange/blue or another accessible palette with redundant shape/line cues; reserve gray/dashed for uncertainty only if the legend says so. A flow arrow means temporal order, a mechanism arrow means supported direction, and a bar terminal means inhibition. Never reuse these meanings silently.
- Quantitative area encodes value proportionally; for circles radius scales as sqrt(value). Label non-quantitative icons as schematic when size could imply scale. A scale bar requires supplied calibration.
- Arrange stable IDs/layers: background, panels, compartments, relations, entities, labels, legend and caption. Use source-map entries for scientific elements and contextual/decoration roles for non-scientific layout. No need to cite a decorative panel border.

## vector.py interface

`compose --spec scene.json --out abstract.svg` is an optional deterministic SVG builder. It also writes `abstract.sources.json`. All coordinates use canvas units, default 1200 x 700. Physical dimensions default 180 x 105 mm. Fixed input produces identical SVG. Edit the JSON and rerun; do not hand edit generated copies and then claim they are reproducible from an old spec.

Top-level keys: `case_id`, `width_mm`, `height_mm`, `canvas` [width,height], `font_family`, `sources` (ID -> `{path,locator,...}`), `items` array, `edges` array. Relative source paths and imported SVG paths resolve against the specification directory. Every scientific item/edge has `evidence` as a nonempty list of source IDs; the actual scientific judgment still belongs to the agent. `role: decoration` exempts an item from evidence requirements. Scientific IDs must be unique across items and edges. `parent` on an item refers to an earlier group item; coordinates are absolute, not parent-relative.

Items have `id`, `kind`, `x`,`y` and, as appropriate, `w`,`h`, `label` (explicit newlines), `fill`, `stroke`, `font_size`, `text_color`, `evidence`, `role`, `parent`. Supported kinds:

- `group`: creates a named layer/group; can contain subsequent items using parent.
- `rect` / `ellipse`: native shape with centered editable multiline label, using box geometry x/y/w/h. A rect accepts `rx` corner radius. Wrap labels yourself with newlines; the helper warns on estimated overflow instead of hiding text or making it microscopic.
- `text`: editable multiline text, x/y are left/baseline; `anchor` may be start/middle/end.
- `path`: SVG `d` and optional fill/stroke/line_width; use for explicit biological geometry. Geometry must be scientifically reviewed.
- `svg`: import another actual editable SVG at x/y/w/h. Children/definitions are inlined as native groups, local IDs/references prefixed, and the source is hashed. No bitmap screenshot conversion. Preserve the imported original as an independent output too. External CSS/classes, fonts or linked resources may need explicit normalization; inspect the result. Rejects external hrefs, scripts, foreignObject and event handlers.

Edges: `id`, `from`, `to` (rect/ellipse item IDs), `relation` (`activation`, `inhibition`, `transport`, `flow`, `association`), `evidence`, optional `uncertain`, `color`, `label`. Connectors attach to box/ellipse borders. Optional `via` is an array of [x,y] points for elbow/manual routing through whitespace. Label is placed near the center of the polyline; inspect and manually change routing or create a separate text label if congested. Association has no arrowhead; uncertain edges are dashed. Add a visible legend for actual semantics. The helper does not choose biological relationships or infer them from labels.

The manifest stores input/spec hashes, evidence IDs, imported SVG hashes, physical text-size warnings, export-independent status and uncertainty. File-backed sources are hashed; example-only inline sources explicitly say synthetic. Sources without files must have an actual locator (e.g., supplied task paragraph) and are flagged as not file-hashed. Do not pass a quotation as proof without locating the actual source. Compose refuses unreferenced evidence IDs and invalid geometry, but cannot establish that a citation supports a claim.

`export --svg FIG.svg --out DIR --stem NAME --dpi 300` tries Inkscape, then CairoSVG, then optional Playwright with an installed Chromium/Chrome/Edge or Playwright-managed browser. Set `SVG_BROWSER_EXECUTABLE` if needed. It exports PNG and vector PDF, records engine/hash/status (and CairoSVG version), reopens PNG and writes its DPI metadata using Pillow. It honors the SVG physical dimensions. If the SVG has only a viewBox/px dimensions, export uses its actual renderer size and records it rather than inventing journal compliance. Some fonts/CSS features render differently between engines; inspect the real previews. In particular, some general SVG/PDF converters drop marker arrowheads or dashes: confirm these symbols survived in the actual exports. Export errors are per-format; a good source is not discarded. Do not treat `status: rendered` as inspected or scientifically verified.

## Bounded recovery

Missing paper: use supported supplied content and identify the exact unsupported claim; avoid replacing it with a remembered pathway. Missing data: retain structure and label the gap in the record rather than fabricate bars. Ambiguous sign: qualify/omit the edge and record uncertainty. Overflow: shorten nonessential prose, wrap, enlarge/rebalance the region or move detail to caption; recheck final size. Missing glyph: select an installed covering font, retain Unicode, rerender. Export failure: use another actual renderer and verify equivalence; deliver partial if none works. Raster-only source: retain the original reference and state which elements were reconstructed; do not claim source preservation or exact editable original text.

The helpers support common vector/data layouts, not chemical structure validation, 3D reconstruction, statistical inference or journal-specific ICC certification. Specialist constraints require the actual appropriate tool and evidence.
