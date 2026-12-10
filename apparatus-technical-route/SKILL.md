---
name: source-bound-scientific-diagrams
description: Create or edit experimental apparatus, biological mechanism and technical workflow figures from actual source materials, preserving editable originals and verifying scientific relationships, data encodings and SVG/PDF/PNG exports.
---

# Source-bound scientific diagrams

Use this skill for source-grounded apparatus, technical route, mechanism and chart drawing or editing. Scientific accuracy precedes decoration. Do not assess experimental feasibility or invent missing data. All resources resolve relative to this SKILL.md; no personal paths are required.

## Runtime and first actions
Read `/input/case.json`, task.md and `environment/resources.yaml` wherever supplied. Enumerate actual input files. Extract case_id and ALL output_contract fields verbatim into a working checklist; preserve their types and nesting in result.json. Work in `/app/work`; save actual deliverables to `/app/output`. The installed skill may be `/skills/weekly-skill`; locate scripts relative to this file. Budget: 900 seconds / 64 requests; allocate roughly 20% source inspection, 45% construction, 25% render/fix, 10% final checks. Save an honest partial result early, then update it. Never spend the budget on installing optional tools.

Classify each requested deliverable separately: new diagram, edit existing figure, biological mechanism, or data chart. Read references/workflow.md for the applicable branch. Complete every requested figure and export, not only the easiest subtask. Produce the scientific synthesis in the diagram itself: correct compartments, signed causal/observational relations and actual data marks matter more than a long evidence document. Do not force every figure into a box-and-arrow template. An existing figure requiring edits MUST retain its unmodified structure, scientific content and identifiable visual elements.

## Scientific representation before rendering
Build a UTF-8 JSON figure specification (see examples/minimal.json) plus an evidence ledger. Every entity, directed connection, spatial constraint, step, numerical label and plotted series needs a stable ID and source locator: file, page/section/table/row, exact relevant observation, and confidence. Read real pages/tables/images: filenames and domain labels are not evidence. Hash inputs with SHA-256. Distinguish source facts, requested edits, layout choices and unresolved interpretations.

Extract entities with quantities, component ports, labels and units; relationships with source/target ports, direction, kind (material/energy/information/sequence/inhibition), conditions, and evidence. Separate physical arrangement from logical succession. A pipe crossing is not a junction. Distinguish duplicate component instances. Do not connect components merely because they are adjacent. Preserve split/merge, recycling, parallelism, termination criteria and waste outlets when supported. Show uncertain relationships only if useful, clearly dashed and explained; otherwise omit and record the uncertainty. Do not treat unknown values as zero.

For each requested edit record before -> after, reason, affected IDs and source. For charts preserve original observations, units, sample sizes, error-bar definitions, scales and categories. Do not infer measurements from a schematic or invent significance.

## Build and inspect
Prefer actual editable SVG with named groups and live text, backed by JSON or a reproducible source script. Use a native editable source if requested. Retain original SVG/PPTX when editing; inspect object IDs and modify only authorized parts. Never wrap a flattened screenshot in SVG and call it editable. SVG groups should distinguish background, entities, relations, labels and legend; give meaningful stable IDs. Match the source's scientific visual grammar (membranes, compartments, apparatus ports, inhibitory bars) where needed.

Prefer the tested executable routes below, adapted to actual case requirements:
- New apparatus/route/mechanism: `python SKILL_DIR/scripts/vector.py compose --spec scene.json --out /app/output/figure.svg`. Read references/vector-interface.md for exact geometry/evidence fields. It supports editable shapes, compartments, paths, border-anchored arrows, inhibition bars, routed connections and inline native SVG charts. Provide dedicated lanes for recycles and explicit junction shapes. Add custom paths for valves, vessels, membranes or detector geometry; generic rectangles alone may obscure the experimental arrangement.
- Existing SVG edit: `python SKILL_DIR/scripts/svg_edit.py --source original.svg --patches patch.json --output /app/output/revised.svg --log /app/output/change-log.json`. Read references/source-diagrams.md. It checks every untargeted XML field is unchanged and refuses overwriting the source. Use custom code for authorized additions/deletions; document these separately.
- Real data chart: `python SKILL_DIR/scripts/chart.py --data actual.csv --spec chart.json --out /app/output/chart`. Read references/data-charts.md. Produces real SVG/PNG/PDF and row-to-mark lineage; rejects hidden aggregation, invalid error bars and clipped values. Use actual raw observations and case-specific transformations, never example values.
- Export: `python SKILL_DIR/scripts/vector.py export --svg /app/output/figure.svg --out /app/output --stem figure --dpi 300`. Tries installed Inkscape, CairoSVG, then real Chromium via Playwright. It logs renderer errors and actual output hashes. A partial export needs repair or explicit limitation.
- Verify: `python SKILL_DIR/scripts/audit.py --svg FIGURE.svg --out checks.json`; add `--manifest chart/manifest.json` for chart outputs. Also use `scripts/semantic_check.py` with an independently source-derived expected graph and the vector composer manifest to detect missing/extra entities, reversed edges, wrong signs/conditions/compartments and missing evidence.

Use the included scripts/diagram.py for simple rectangular workflows ONLY. It accepts manually verified positions and explicit polyline routes; it does not infer science or solve complex layouts. For specialized apparatus/biology draw custom SVG paths/groups or adapt the source. Use matplotlib for actual data charts, with svg.fonttype='none'. A text outline alone is not the requested figure.

Use a restrained colorblind-friendly palette with redundant line styles, avoid color-only distinctions, and provide a consistent legend. Keep labels short but scientifically complete. At intended final size check readable text (normally >=8 pt), margins, routes behind labels, correct arrow endpoint and no confusing crossings. A roadmap must show input/method/output and meaningful dependencies, not just a list of stage names. Keep figure labels synchronized with the task's numbering.

Export actual SVG, PNG and PDF when requested. Choose installed Inkscape, CairoSVG, office renderer or browser tools after checking capabilities. PNG dimensions must equal physical_inches * requested_dpi, not merely have DPI metadata. Preserve PDF vectors; check pdffonts for embedding and pdftotext for missing text. Discover real CJK fonts with fc-list or equivalent; do not claim fallback fonts are embedded without testing. If glyph outlining is needed, keep a separate live-text editable SVG and explain the outlined export. Preserve aspect ratio and use white/transparent backgrounds as requested.

Render and OPEN every page/panel preview with available image tools. Inspect both full figure and dense regions at target size. Compare source and edit side by side: missing component, direction, quantity, biological compartment, chart series, legend, clipping, overlap, font substitution, low resolution. Fix and rerender. XML parsing and file existence alone do not establish correctness. No visual tool available: report that inspection limitation explicitly, still perform structural and export checks.

## Final artifacts and checks
Deliver editable sources, requested exports, evidence ledger, change log, version/hashes, reproducible command/script, and result.json. Follow original output_contract; add fields only when allowed. Include case_id, honest status, artifact paths, sources and uncertainty using the contract's names. Paths must point to existing final files. Use relative paths when possible. Independently compare the source-derived expected entities/relationships with rendered IDs and labels; do not generate the alleged gold standard from the finished drawing.

Use statuses complete, partial, blocked, failed only if compatible with the provided schema. Distinguish missing materials, ambiguous evidence and tool/runtime failure. Never silently substitute a different target format. Preserve useful partial editable work if export fails. Record actual versions, elapsed time and real checks; do not invent benchmark gains or claim formal cases passed. The platform runs comparisons; illustrative examples are not benchmark evidence.

## Dependencies and reproducible examples
Version 2.0.0. Python 3.10+; standard library for compose, patch, semantic checks and SVG audit. Optional plotting requirements are in requirements.txt; export alternatives in requirements-render.txt. Use preinstalled tools first. Resources are included, derived from the author's MIT-licensed source-linked scientific figures toolkit. No private filesystem, account or network service is needed at runtime.

Examples are synthetic interface demonstrations, not official case answers. `examples/route.json` illustrates two parallel measurements and a synthesis milestone; `examples/expected-graph.json` supplies independently specified semantics. `examples/measurements.csv` and `examples/chart.json` illustrate actual table-to-plot execution. The workorder overrides every example value and label.

```sh
python SKILL_DIR/scripts/vector.py compose --spec SKILL_DIR/examples/route.json --out /app/work/demo/route.svg
python SKILL_DIR/scripts/semantic_check.py --expected SKILL_DIR/examples/expected-graph.json --actual /app/work/demo/route.sources.json --out /app/work/demo/semantic-check.json
python SKILL_DIR/scripts/vector.py export --svg /app/work/demo/route.svg --out /app/work/demo --stem route --dpi 300
python SKILL_DIR/scripts/chart.py --data SKILL_DIR/examples/measurements.csv --spec SKILL_DIR/examples/chart.json --out /app/work/chart-demo
python SKILL_DIR/scripts/audit.py --svg /app/work/chart-demo/figure.svg --manifest /app/work/chart-demo/manifest.json --out /app/work/chart-demo/checks.json
```

## Minimal standard-library invocation
Python 3.9+ standard library is sufficient for the workflow SVG helper:
`python scripts/diagram.py examples/minimal.json --out /app/work/demo`
Produces example-only editable SVG and a structural check report. For real cases replace the example with facts from actual sources. See references/workflow.md for export commands, edit safeguards and failure recovery. Dependencies for optional export: installed Inkscape or CairoSVG; inspect environment first. No network is required by the helper.

Optional developer validation: `python SKILL_DIR/scripts/selfcheck.py` runs synthetic functional and mutation checks in a fresh temporary directory. Requires plotting/export dependencies plus PyMuPDF for inspecting PDF content. This is not a formal benchmark; see references/local-validation.json for the author run.
