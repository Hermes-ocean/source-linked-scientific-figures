---
name: evidence-pathway
description: Create or edit source-grounded biological mechanism and pathway diagrams with distinct interaction semantics, compartment-aware layouts, editable SVG and inspected PDF/PNG exports. Use for scientific diagram workorders and source-preserving figure revisions.
---

# Evidence Pathway 2.0

Produce the requested figure, not merely a plan or a textual description. Scientific correctness takes priority over decorative complexity. This skill supplies a source-to-graph workflow and a portable SVG audit/export helper; it does not contain official case answers.

## Start from the actual workorder

Read `/input/case.json`, the actual task.md, and `environment/resources.yaml` wherever provided. Inventory referenced materials before choosing tools. Copy every original `output_contract` field and its required types into a checklist; keep `case_id` exactly. Task-specific filenames, formats, edit constraints and output schema override defaults below. Work in `/app/work`; persist real deliverables early in `/app/output`. Discover this skill's scripts relative to its installed directory, normally `/skills/weekly-skill`.

Read primary source files, including PDF figure captions and relevant results paragraphs. Use available PDF extraction and rendered pages together when subscripts, symbols, arrows or columns are ambiguous. A filename, topic label, abstract alone, or retrieved snippet is not evidence for a mechanism. Record exact page/figure/table/row or paragraph locators. If supplied data are not biological, satisfy the actual chart/edit request using the actual data instead of inventing a pathway.

Within the 900-second / 64-request budget, reserve roughly the last quarter for exports, visual inspection and result assembly. Save a partial result if resources are unavailable; distinguish missing material, unresolved interpretation and tool failure. Never spend the whole run installing packages. Inspect installed renderers first.

## Use the executable path

Read [references/interface.md](references/interface.md) before generating or editing. For new mechanism diagrams, prepare an evidence-linked scene and use `scripts/scene.py`; this supplies editable geometry, correct endpoints, automatic semantic legend, evidence metadata and layout warnings. For existing SVG edits, use `scripts/patch_svg.py` to preserve untargeted objects and generate a verified change ledger. Follow the chart branch in the interface for numerical plots. Helpers are optional when the original format requires another tool, but their invariants still apply. Do not spend the run rebuilding capabilities already supplied here.

Before layout, create a coverage matrix: each requested figure/panel/entity/relation/edit/export -> its planned artifact and source locator. Include parallel branches, feedback and all requested outputs. Before final delivery mark every row delivered, uncertain or missing with a reason. This prevents one polished panel from displacing the rest of the workorder.

## Evidence model before drawing

Create `/app/output/evidence.json` with input file hashes, case/source versions, entity records, relation records, data encodings and unresolved questions. Read [references/semantics.md](references/semantics.md) for the biological decision rules. Every displayed entity and relationship needs a stable unique ID linked to an evidence record, not only a global bibliography.

Entities: `id,label,kind,species,compartment,source,locator,original_label`; include aliases or modification state when relevant. Relations: `id,source_id,target_id,kind,direction,evidence_status,source,locator,qualifier`. Distinguish a locator named source from a graph endpoint named source_id. Source may be an explicit task instruction; record that honestly. Unresolved locations stay unknown, not guessed. Keep negative results and context restrictions. Do not introduce inferred causal links between co-mentioned entities.

Data encodings: retain source column, units, transformation, domain, palette, missing-value treatment and exact plotted values. Validate row-to-node mapping and duplicate IDs. Compute scale limits once, then reuse the same mapping to draw both marks and legend. Do not fabricate significance or recompute scientific statistics outside the workorder. Unmeasured is not zero.

## Choose create or preserve-edit

For existing SVG/draw.io/vector sources, copy the original, hash it, inspect IDs and styles, and patch only requested objects. Keep original geometry, labels, data, layers and unaffected objects. Preserve an untouched original outside the final edited filename. Write a machine-readable change log with old/new values and reason. Do not redraw the whole diagram when a local change suffices. Render original and edited versions; inspect that only intended regions changed. If only raster input exists, clearly distinguish a reconstructed editable version from an original vector source, and preserve the original image as a reference. Never claim a screenshot embedded in SVG is editable geometry.

For new diagrams, draw vector nodes, paths and live text in SVG with named groups `compartments`, `relations`, `entities`, `labels`, `legend`. Give objects stable IDs matching evidence records; attach source details in `<title>` or `<desc>`. Use local inline styles, SVG namespaces, explicit width/height and viewBox; avoid external fonts/images or scripting. Generate XML using an escaping library rather than injecting unescaped biological labels.

Layout extracellular ligands, membrane receptors, cytoplasmic signaling and nuclear outcomes in explicit lanes when supported. Receptors straddle the membrane; do not force unknown entities into the nucleus. Use a consistent main flow, parallel branches and an outer route for feedback. Calculate edge endpoints at node boundaries, keep inhibition bars clear, and route crossings away from labels. Binding is not activation; a phosphorylation label does not by itself prove activation. For multi-input processes use a reaction/junction node. For transport show compartment-specific copies linked as the same underlying entity. Do not merge copies with distinct states or compartments.

Prefer a restrained colorblind-friendly palette (#0072B2 blue, #D55E00 vermilion, #009E73 green, #666666 neutral) plus shapes/line endings so color is not the only encoding. Use at least 9-point equivalent labels at final publication size, typically 10–12 pt. Split crowded diagrams into labeled panels before shrinking labels. Define all line styles, node shapes, abbreviations, uncertainty markers and data scales in the legend; include only used encodings. Use an inhibition T-bar and an activation arrow; use non-directional binding and clearly labeled modification/transport. Put speculative edges in a distinct dashed style and explicitly call them hypotheses. Use dashed lines for only one stated meaning, or otherwise distinguish and explain them.

## Export and inspect actual artifacts

Use installed vector tooling or the helper:

```bash
python /skills/weekly-skill/scripts/artifact_check.py /app/output/figure.svg --out /app/output --dpi 300
```

Helper checks IDs, image embedding, missing references and SVG text; exports using CairoSVG when available, otherwise Inkscape or PyMuPDF. Python 3.9+ is sufficient for audit. CairoSVG is optional (`python -m pip install cairosvg` if permitted and needed); Inkscape CLI is an alternative. Optional PyMuPDF (`python -m pip install pymupdf`) is a headless fallback; check its preview for font/SVG feature differences. If no renderer works, retain SVG and report missing exports, never rename another format to .png/.pdf. Existing compatible renderers can be used instead. Helper reports do not certify scientific accuracy or visual quality.

Open/render every final figure at full canvas and final-size crop. Inspect clipping, collisions, missing glyphs, node placement, arrow direction, inhibition endpoints, feedback, legend consistency and numeric values against source. Fix defects and re-export. PDF/PNG must come from the final editable source, not an earlier revision. Check PNG pixel dimensions against requested physical size and DPI, PDF page dimensions and fonts. If fonts must be outlined for distribution, also retain live-text editable SVG. Record renderer/version and actual checks in export report. Do not mark visual checks passed unless the rendering was inspected.

Prove editability by changing one label in a temporary copy, rendering it and checking the changed label without overwriting the final. For edit tasks additionally compare source object counts/IDs and all untouched fields, noting any unavoidable conversion loss.

## Final structured result

Write `/app/output/result.json` preserving ALL original output_contract fields, types and case_id. Add evidence/change/export references where allowed; if schema is closed put auxiliary metadata in sidecar files. Include main artifacts and relative paths, honest status (`complete`, `partial` or `failed` only if allowed by schema), sources with locators, uncertainty, modifications and human confirmations (none unless actually supplied). Verify each linked file exists and is nonempty. Enumerate requested versus delivered outputs and unresolved constraints. Do not substitute this generic schema for a case-specific contract.

Default sidecars: `evidence.json`, `changes.json`, `export_report.json`; editable `figure.svg`, rendered `figure.pdf` and `figure.png`. Add figure caption describing evidence boundaries and encoding when requested. Final response points to actual files and clearly identifies remaining limits. Do not invent baseline improvements, scores, source contents or successful exports.

## Usage, examples and limits

For a standalone request, provide a source document, optional existing figure and an output specification; invoke “Use evidence-pathway to create/edit this mechanism diagram.” Follow the same evidence/edit/export workflow in user-selected paths. See [examples/minimal.md](examples/minimal.md) for a synthetic demonstration and [references/semantics.md](references/semantics.md) for ambiguity handling. This skill is not a pathway database, biological discovery engine or statistical inference system. External nomenclature verification is optional and must not replace supplied primary evidence. Version 2.0 resources are original, reusable under the included MIT license. Maintain by updating semantics and helper together and rerunning the synthetic check after changes.


