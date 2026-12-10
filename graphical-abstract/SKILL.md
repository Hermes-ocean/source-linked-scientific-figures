---
name: editable-graphical-abstract
description: Create and revise single-page scientific graphical abstracts from papers, source figures and measured data; preserve scientific meaning, editable vector layers, element-level evidence and verified SVG/PNG/PDF exports.
---

# Editable graphical abstract

Produce the actual requested figure and its editable source. A useful abstract lets a reader identify the research question, method, central finding and bounded conclusion on one page. Encode the source-specific science, not a generic pathway decorated with keywords. If the workorder instead asks for a particular chart or source edit, fulfill that exact request; do not add unrelated panels to satisfy a template.

## 1. Read the real workorder

Read `/input/case.json`, the provided `task.md` and `environment/resources.yaml`. Follow referenced files rather than treating filenames or topic labels as facts. Locate this skill relative to its installed SKILL.md (typically `/skills/weekly-skill`). Work under `/app/work`, deliver actual files under `/app/output`.

Extract case_id, **all original output_contract fields and types**, requested figure/panel names, source assets, dimensions, fonts, export formats and edit restrictions. Save a truthful partial result.json early, retaining the original schema. Do not substitute a sample schema. Check file availability and installed tooling in a single discovery pass. Reserve roughly the final quarter of the available execution budget for rendering, repair and delivery; do not spend the run on planning or dependency installation. Save a usable editable draft as soon as the content is grounded.

## 2. Establish the scientific argument before drawing

Read actual source tables, primary paper sections, captions and supplements. For visual mechanisms or image-based tables, render the relevant PDF pages and inspect arrows, labels and symbols; text extraction alone can reverse a relationship. Use available PDF/OCR tools listed by the environment; OCR numerals require page cross-checks. Do not infer a figure's biological meaning from the name “figure03”. A provided source or actual paper takes priority over an erroneous domain label.

Write a compact content/evidence plan in `/app/work`: question, experimental system and condition, method, strongest supported result, bounded conclusion, and required entities/relations/data. Each scientific object needs an evidence ID with file SHA-256/version and precise page/figure/table or sheet/row/column. Record relations as `(source entity, signed relation, target entity, compartment, condition, evidence, certainty)`; distinguish direct action, downstream effect, transport, association and hypothesis. Preserve species, gene/protein identity, units and normalization. An observation must not become a causal arrow. An uncertain mechanism uses an explicit dashed-edge legend and qualified language, or is omitted.

Read [references/abstract-design.md](references/abstract-design.md) for the content-to-page method and drawing helper interface. Select and combine only the routes needed:

- **New mechanism/workflow:** read [references/source-diagrams.md](references/source-diagrams.md). Build compartments and source-specific directed/sign-aware relations. `scripts/vector.py compose` can create editable SVG from an evidence-linked scene and include existing chart SVG as native vector groups. Use custom SVG when specialized biological geometry is clearer. Do not force a complex mechanism into a row of generic rectangles.
- **Data chart:** read [references/data-charts.md](references/data-charts.md). Inspect the actual dataset and supplied statistical definitions. `scripts/chart.py` handles tidy CSV line/scatter/bar/heatmap with exact record-to-mark mappings; custom plotting is appropriate for other types, wide data or authorized transformations. Do not invent means, significance, missing observations, error definitions or scale bars. Keep actual source data, plotting code and chart config. Never plot numbers transcribed from an example instead of the actual file.
- **Edit existing source:** inspect the original editable structure first. Use [references/source-diagrams.md](references/source-diagrams.md), “Source-preserving edits”, and `scripts/svg_edit.py` for ID-targeted patches. Copy and hash the original, alter only requested objects, retain all unaffected panels/text/data/topology and compare before/after. Redrawing a similar-looking image is not source preservation. If PPTX/other native source is requested, edit and deliver that native source with real previews; an SVG replacement alone does not satisfy it.

## 3. Compose and export actual artifacts

Use task dimensions and layout first. Otherwise a compact left-to-right or top-to-bottom narrative with 2–4 meaningful zones works; four boxed headings are optional, not scientific content. Prefer one visual focus and a short result headline. Give entities independent native shapes, text and connectors with stable IDs, named panel/compartment groups, and consistent reading order. Use editable text, vector chart marks and shape geometry; a screenshot inside SVG/PPTX is not editable science. Native embedded SVG groups retain editability; external image links may break and must be packaged or embedded.

Match colors, shape/line style and legends to semantic roles; label quantitative color scales with units. Equal values use equal encoding across panels. Do not use icon size to imply an unsupported measurement. Separate condition labels from entities, avoid arrows through text, attach connectors to borders and keep inhibition terminals distinct. Every key scientific ID must map to evidence, including edge sign and conclusion. Preserve the narrower interpretation if evidence conflicts.

For manually authored or patched SVG, use:

```sh
python SKILL_DIR/scripts/vector.py export --svg /app/output/abstract.svg --out /app/output --stem abstract --dpi 300
```

This tries installed Inkscape, then CairoSVG, then optional Playwright with a real Chromium browser, and writes real PNG/PDF plus an export record. Read failures: editable SVG remains useful, but requested exports are incomplete until a real renderer succeeds. Do not rename an SVG to .pdf or claim a generated preview was inspected. For task-specific dimensions/CMYK/TIFF use actual available conversion tools and verify the result. SVG/PDF are vector; raster DPI is a separate property.

## 4. Check the science and the rendered page

Run `scripts/audit.py --svg FIG.svg --out checks.json`; add `--manifest manifest.json` only for chart.py manifests. It checks XML structure, IDs/live text and, for charts, source-record mappings; it does **not** certify scientific truth or visual quality. Review independently:

1. Entity identity, spatial compartment, edge source/target/sign/directness/condition match actual evidence. Every major result/conclusion is justified and properly qualified. Short scientific synthesis is required; a collection of quotations is insufficient.
2. Data marks, category assignments, extrema, zero values, scales, units, supplied errors and annotations match actual rows. Re-read raw values, not only the generated manifest. No unsupported interpolation or silent aggregation. Legend semantics and panel scales agree.
3. Open the full rendered PNG and inspect at final physical size; inspect crops of dense mechanisms, axes and legends. Check glyphs/subscripts, readable final text (usually >=7–8 pt), clipping, overlap, arrowheads, panel order, grayscale distinction and visible changes in edits. Fix the actual problem and rerender. Never claim visual review from XML parsing alone.
4. Check SVG has meaningful live text and individually editable marks/groups, not only a token text node beside a flattened body. Open/rasterize the PDF and compare it with the SVG/PNG; check page count/physical dimensions, fonts and vector content with available tools. Check PNG pixels/DPI/color mode, source dependencies and requested transparency. A check unavailable in this environment is `not_checked` with its reason.

## 5. Finish the original contract

Deliver the requested native/editable files, SVG/PNG/PDF as required, reproducible drawing/plotting script plus configuration, `source-map.json`, `change-log.json`, and actual export/check records. Keep records short enough to be useful. Each record identifies its source, element ID, transformation/units, status, uncertainty and any confirmation; record human confirmation as absent unless it actually occurred. Use relative artifact links in result.json, preserve case_id and every original contract field, and verify every linked file exists. Put extra metadata in sidecars when the contract forbids extra keys.

Distinguish `missing_input`, `uncertain_interpretation`, `tool_unavailable`, and `runtime_failure` in the appropriate contract status/error fields or sidecars. Deliver the supported portion and name the precise limitation. No invented sources, software state, scores or comparative gains. Platform comparisons are produced by the evaluator.

## Installation and reproducible example

Version 1.0; self-contained UTF-8 text resources. Python 3.10+. The compose/edit/audit helpers use the standard library. Chart dependencies are in `requirements.txt` (PyPI); use installed packages first, optionally `python -m pip install -r SKILL_DIR/requirements.txt` when installation is allowed. Export uses installed Inkscape or CairoSVG (CairoSVG also needs system Cairo), with Pillow for explicit PNG DPI. Optional `requirements-render.txt` lists CairoSVG and Playwright. Playwright needs an installed Chromium/Chrome/Edge or `python -m playwright install chromium`; `SVG_BROWSER_EXECUTABLE` selects a specific executable. Discover tools first rather than installing every fallback. Do not assume an executable or font is installed. Discover actual fonts, test required Unicode glyphs, and respect font licenses. No external service, personal path or credential is required. Tool scripts originate from the author's source-linked scientific figures toolkit and are included here; this entrypoint and composition/export helper specialize it for graphical abstracts. All example content is synthetic and is not a formal case answer.

```sh
python SKILL_DIR/scripts/vector.py compose --spec SKILL_DIR/examples/abstract.json --out /app/work/example/abstract.svg
python SKILL_DIR/scripts/vector.py export --svg /app/work/example/abstract.svg --out /app/work/example --stem abstract --dpi 300
python SKILL_DIR/scripts/audit.py --svg /app/work/example/abstract.svg --out /app/work/example/checks.json
python SKILL_DIR/scripts/chart.py --data SKILL_DIR/examples/measurements.csv --spec SKILL_DIR/examples/chart.json --out /app/work/chart-example
```

The synthetic abstract example produces layered SVG, an evidence/source manifest and real exports when a renderer is available. It illustrates interface and editability, not validated scientific findings. For an actual case replace the complete scene and evidence with the actual workorder materials. Helpers are optional primitives; adapt them rather than restricting task completion to their supported geometries.
