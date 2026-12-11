---
name: source-bound-scientific-diagrams
description: Draw and revise source-grounded experimental apparatus, biological mechanisms, technical roadmaps and data figures. Deliver scientifically faithful editable artwork, source-preserving edits and inspected SVG/PNG/PDF exports.
---

# Evidence to usable scientific figures — v3.0

The deliverable is the requested finished figure, not an explanation of how to draw it. Use actual case materials to communicate the science: what acts on what, in which compartment/condition, with which measured or supported consequence. All bundled scripts are optional aids; adapt the implementation when the real task exceeds their interfaces.

## Start with the case, finish every requested artifact
Read `/input/case.json`, task.md and the supplied environment/resources.yaml. Locate and inspect all referenced inputs; filenames and topic labels are not evidence. Extract exact `case_id`, output_contract fields/types, figure names, requested modifications, formats and sizes. Work in `/app/work`; deliver under `/app/output`. Resolve SKILL_DIR from this file (typically `/skills/weekly-skill`).

Make one short worklist: figure -> input -> intended scientific message -> editable format -> exports -> acceptance conditions. If a case requests several figures, give each a usable draft before polishing one. Save a truthful partial result.json early using the original schema. No installation, example execution or exhaustive self-testing is needed during the official case. Use preinstalled tools; keep roughly the last 200 of 900 seconds for viewing and correction. Default execution budget is 64 requests: batch reads and rendering. Do not spend this budget constructing duplicate evidence databases.

For each figure, inspect the source first, create the requested artwork, render it, inspect its meaning and readability, correct the largest concrete defect, and deliver. Read ONLY the relevant branch below.

## Choose the scientific representation

**Existing editable figure:** read [source-diagrams.md](references/source-diagrams.md), source-preserving edits. Inspect original groups, objects, text, transforms and styles. Hash and retain original, apply targeted changes, render before/after at the same size. `svg_edit.py` patches original IDs and verifies untouched XML fields. Use native PPTX/other native formats when requested. For structural edits write deliberate custom XML/native-object operations; do not rebuild unaffected panels. Keep the requested modifications visible and retain original scientific labels, numerical values and connectivity. A raster inside an SVG is not an editable reconstruction.

**Biological mechanism:** read [scientific-reading.md](references/scientific-reading.md). Read actual primary text, caption and relevant source figure, including conditions and limitations. Render PDF pages when arrows, subscripts or spatial relationships matter. Construct compartment-aware entities and signed, conditional relations. Explain the mechanism by coherent geometry and short specific labels. Do not replace biological content with generic stage boxes or quote fragments; preserve the source's actual scientific reasoning. A claim that a molecule increases is not automatically an activation arrow to the next molecule.

**Apparatus / technical route:** identify actual units/ports, physical versus logical relationships, material/energy/information flows, sequence, parallel branches, return loops and outputs. Apparatus requires recognizable arrangement and interfaces; technical routes require methods, intermediate products and dependencies. Choose a spatial schematic or stage layout accordingly. A line crossing is not a junction. Explicitly show supported branching, waste exits and recycles; do not invent connections to make the graph look complete. Use native SVG paths/groups and custom component geometry when needed.

**Data chart:** read [data-charts.md](references/data-charts.md). Load actual numeric data and map columns/records to marks. Preserve scale, units, uncertainty definition, category order and missing observations. Plot the requested comparison; do not substitute an unrelated easy chart. `chart.py` supports tidy line/scatter/bar/heatmap; for other types or documented missing data write a short task-specific plotting script. Keep raw source, transformation and plotting code. Never invent p-values, sample sizes, error bars or values. Interpret a plotted trend only within the provided evidence.

## Build the smallest sufficient source representation
Use one compact source map, not repeated transcriptions. Each important scientific entity, edge and data series needs an ID and precise file/page/figure/table/record locator. Include the original input hash/version, observed fact, any transformation and unresolved interpretation. Design choices (placement/colors) are distinct from sourced scientific claims. If using vector.py, its evidence map can serve as this ledger after enriching source locators; no second manifest is required.

Make the figure itself answer the reader's question. Use a short scientific title, consistent abbreviations, meaningful compartments, clear reading order, visible outputs and a legend for every ambiguous symbol. Use at least one redundant cue besides color. Preserve required scientific detail rather than shrinking the whole figure; wrap text, widen the canvas within constraints or use panels. Absent size instructions, a 180 mm wide figure with approximately 8–10 pt text is a useful starting point. Do not automatically choose a poster canvas.

## Executable routes
Read [vector-interface.md](references/vector-interface.md) only when composing through the helper. Custom SVG remains appropriate for complex source-specific imagery.

```sh
python SKILL_DIR/scripts/vector.py compose --spec scene.json --out /app/output/figure.svg
python SKILL_DIR/scripts/svg_edit.py --source original.svg --patches patch.json --output /app/output/revised.svg --log /app/output/changes.json
python SKILL_DIR/scripts/chart.py --data actual.csv --spec chart.json --out /app/output/chart
python SKILL_DIR/scripts/vector.py export --svg /app/output/figure.svg --out /app/output --stem figure --dpi 300
```

Use ONLY the commands relevant to the case. Compose supports rect/ellipse/path, compartment groups, inline vector charts, signed edges, explicit ports and routed connectors. Place labels on clear route segments with label_position; never accept a midpoint label covering a node. Keep live text, named IDs and individually editable geometry. Keep scientific colors/line styles and legend synchronized. Existing raster evidence may be preserved as a clearly identified raster element, but never claim it is editable vector science.

Export uses installed Inkscape, CairoSVG or real Chromium; keep original editable source even if conversion fails. Check actual PNG pixel dimensions, PDF page dimensions and text, and required fonts. Missing font or converter: try an available alternative once, then report the precise partial limitation. Do not simply change extensions or report unexecuted commands as successful.

## Inspect, diagnose, repair
Open every delivered PNG or rendered PDF, at full-page and dense-region scale. Compare it against the actual source/workorder. Use [review-cards.md](references/review-cards.md) for a short defect-led review, not a self-awarded score.

- Science: required entity identities, amounts, compartments, arrow direction/sign, conditions, chronology, source chart values and requested edits.
- Appearance: no overlapping labels, incorrect junctions, cropped arrows, illegible final-size text or missing glyphs; distinguish flow categories and preserve panel hierarchy.
- Files: actual editable structure and requested exports exist; every contract field/path is populated truthfully.

For helper-composed figures, `python SKILL_DIR/scripts/layout_check.py --scene scene.json --manifest figure.sources.json --out layout-check.json` reports box overlap, text-fit estimates, out-of-canvas routes and connectors through unrelated entities. It does not infer biology or replace visual inspection. For sources with nesting, shared paths or special shapes evaluate the warning rather than removing valid scientific relationships.

`audit.py --svg FIG.svg --out audit.json` checks structure; add `--manifest chart/manifest.json` for independent source-record checks. `semantic_check.py` is optional when an independent source-derived expected graph is already useful; never manufacture a reference from the output. Fix defects in the source/script and rerender; record actual corrections, not anticipated improvements. With limited time, prioritize wrong/missing science, incomplete requested outputs, unreadable labels, then decorative refinement.

## Deliver using the original output contract
Keep all original result.json fields and case_id, with status vocabulary/types from the case. Link actual editable sources, requested exports, evidence/change records and reproduction command. Use relative paths and verify that referenced files exist. Explain missing materials separately from uncertainty and software failure. Record user confirmation only when it happened. Do not claim benchmark success or high scores from local script tests. If some work is incomplete, deliver the usable portions and identify the exact remaining gap.

## Resources and examples
Python 3.10+. Compose/edit/layout/semantic/SVG checks use the standard library; chart dependencies are in requirements.txt; optional export dependencies in requirements-render.txt. No external account or personal filesystem is needed. Sources are included in the MIT-licensed project; third-party references informed only design principles, listed in references/design-notes.md. No third-party skill code was added for v3.

`examples/route.json` and `examples/measurements.csv` are synthetic interface examples, never official case data. To explore the interface run compose/export on route.json or chart.py with examples/chart.json. Developer-only `scripts/selfcheck.py` exercises synthetic cases and requires optional rendering packages plus PyMuPDF. Do not run selfcheck during the official task. The compact helper diagram.py is retained for compatibility; vector.py is more capable.

Developer-only `scripts/layout_selfcheck.py` verifies v3 route, typography and overlap diagnostics with synthetic mutation tests. It writes to a new temporary directory and needs an available export renderer.
