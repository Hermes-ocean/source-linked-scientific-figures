---
name: source-linked-scientific-figures
description: Generate and edit scientific data charts, biological mechanism diagrams and multi-panel figures from actual source materials, with source-preserving revisions, editable SVG and verified PNG/PDF exports.
---

# Source-linked scientific figures

Deliver the requested figure, not just instructions or plotting code. Work from the actual case materials; a filename, topic label or example is not evidence. Use this skill for data plots, figure restyling and source-bound scientific diagrams. It does not select statistical methods or invent experiments.

## Start with the case contract

1. Read `/input/case.json`, `task.md` and `environment/resources.yaml` when present. Inspect referenced files and directories. Extract the case ID, original `output_contract`, task-specific instructions, expected files, figure/panel identities, source versions, sizes, fonts, units and editing restrictions into `/app/work/workorder.json`. Paths are runtime paths; find this skill's scripts relative to this SKILL.md, not the current directory. Do not assume the skill is installed at its authoring location.
2. Work under `/app/work`; create `/app/output`. Save an early `result.json` using **all original output_contract fields and their exact types**, including `case_id`, with truthful pending/partial states. Never replace that schema with this skill's example schema. Update it as real artifacts are produced. The execution has a finite budget: prioritize requested artifacts and validation over extra documentation.
3. Inventory sources: actual data tables/sheets/columns, source SVG/PPTX and primary papers including captions, figures, supplements and page numbers. Compute SHA-256 for actual input files. Read PDF text with the available parser; inspect rendered pages for symbols, arrows, layout or image-based evidence. OCR is a fallback and numerical transcription must be cross-checked against the page. If material is absent, say which file/fact is missing; do not infer it from an unrelated source.
4. Select the route below. Read only the relevant reference. Deliver partial useful work if one part is blocked; distinguish missing input, unverified interpretation, unavailable software, and actual runtime failure.

## Route A — numerical charts

Read [references/data-charts.md](references/data-charts.md). Establish row/field to mark mappings before styling. Inspect the real data, its types, units, missingness, groups and provided statistical outputs. Preserve zeros; do not silently coerce strings to numbers, replace missing values, interpolate or aggregate. Do not recompute significance or choose tests. Use supplied statistics and error definitions; otherwise omit unsupported marks and disclose the gap.

For ordinary long-form CSV line/scatter/bar/heatmap plots, `scripts/chart.py` provides a validated reusable pipeline, traceable SVG mark IDs, PNG/PDF exports and a manifest. Run `python SKILL_DIR/scripts/chart.py --help` and read its specification in the chart reference before use. Adapt it or write a case-specific script when the task needs boxplots, multiple panels, wide tables, specialized geometry or other exact requirements. The helper is optional; do not force the case into its supported types. Preserve original tables and record any reshape/conversion with reversible source locators. Save the actual plotting script and style configuration with the final artifacts.

## Route B — biological mechanisms, schematics and workflows

Read [references/source-diagrams.md](references/source-diagrams.md). Before drawing, build an evidence ledger of entities, directed signed relations, compartments and uncertainty tied to actual primary-source pages/figures. Distinguish observation from proposed mechanism, direct interaction from downstream association, and experimental condition from biological entity. A polished generic pathway with correct names but unsupported edges is a failure.

Create a real editable vector: SVG groups with stable IDs, text nodes, shapes and connectors; use marker arrowheads and distinguish inhibition from activation. Prefer explicit SVG coordinates and standard fonts. Use the ledger to check every relation and spatial constraint. Write a short meaningful scientific caption that conveys what the source actually establishes and its limits. A list of quotations or labels does not substitute for scientific synthesis. Export real previews with an available SVG renderer; if unavailable use a compatible vector PDF route and inspect its equivalence. Do not deliver a screenshot wrapped in SVG.

## Route C — edit an existing figure

Read [references/source-diagrams.md](references/source-diagrams.md), section “Source-preserving edits”. Copy the original and parse its native structure first. Preserve unaffected panels, graph topology, data, text, IDs, grouping and source evidence. Make the requested changes in the existing source; a newly redrawn approximation is not an edit. `scripts/svg_edit.py` supports ID-targeted patches and checks untouched XML fields; its interface and limitations are in that reference. Record changed element IDs and before/after attributes. Compare semantic structure and rendered before/after images. If only a raster is available, retain it as a locked reference and disclose reconstruction limits; never call raster text or traced outlines editable text. Make further original source formats editable if the case asks for them; SVG is not a substitute for specifically requested PPTX.

## Close the loop: scientific and physical validation

Run `python SKILL_DIR/scripts/audit.py --svg FIG.svg --manifest MANIFEST.json --out CHECKS.json` when using its manifest schema; use `--svg` alone for independently authored SVG. It checks structure, file existence, hashes and source-backed numerical mappings, but **does not certify scientific correctness, font appearance, layout or vector PDF contents**. Complete those checks directly:

- Scientific entities: exact source spelling, Greek characters, subscripts, species/gene/protein conventions; no unsupported entity or interaction. Spatial relations: correct compartments, panel assignment, connector endpoints, direction and sign.
- Data encoding: check each mark against the mapping table and the actual input; independently check representative extreme and intermediate values, all series assignments, units/conversions, zero and log domains, error lengths and supplied significance labels. Do not treat successful rendering as evidence of correct data.
- Annotations: labels, units, legend-series match, error definition, sample sizes, condition/context, panel labels and caption agree with the materials. Omit unknown n/p-values rather than inventing them.
- Editability: parse SVG for live `<text>` nodes and independent vector marks/groups; inspect it for embedded raster chart bodies and text converted to paths. A nonzero text-node count alone is insufficient. Verify requested Office files have editable native objects and produce real rendered previews.
- Exports: open PNG, SVG and PDF; inspect a rendered full page and crops at final physical size for missing glyphs, cutoffs, overlaps, ambiguous arrowheads, unreadable legends and misaligned panels. Verify requested dimensions, DPI metadata, color space, transparency, page count and fonts with available tools. SVG/PDF are vector; DPI applies to raster content, not a claim of vector quality. Keep SVG editable even if submission PDF embeds/subsets fonts. Never claim CMYK or font embedding without checking. An RGB-to-CMYK TIFF conversion alone does not prove a journal-specific ICC profile.

Fix found errors, rerender and record actual verification results. If a check cannot run, mark it `not_checked` with a reason, not `passed`. Avoid repeated blind redraws. Finish final files and contract JSON before optional polish.

## Delivery

Place all requested actual artifacts in `/app/output` and link them using existing contract fields. Retain source/editable files, requested exports and real previews, reproducible scripts/config, `source-map.json` (or CSV), `change-log.json` and `checks.json` as applicable. Do not copy private tokens or irrelevant inputs. Record source file hashes and locators (table sheet/row/column; paper page/figure; SVG element ID), units, transformations, statuses, uncertainty and manual confirmations. Put extra metadata in separate sidecars if the original contract does not permit additional fields. Validate `result.json` against the **original** contract and ensure every linked artifact exists. Report partial completion honestly; do not invent platform benchmark gains, runtime measurements or unseen cases.

## Installation and minimal invocation

Resources are UTF-8 text; no external personal files or bundled fonts. Python 3.10+ is required for the helpers. `chart.py` needs matplotlib >=3.6, pandas >=1.5, numpy >=1.23, Pillow >=9; `audit.py` uses only the standard library. `python -m pip install -r SKILL_DIR/requirements.txt` installs dependencies if allowed; use available tools if installation is unavailable. Discover installed CJK fonts with `fc-list :lang=zh` or matplotlib font_manager; preserve Unicode text and verify glyph coverage. Dependencies are from PyPI; fonts are user/system supplied and their licenses remain applicable. CairoSVG/Inkscape/LibreOffice are optional environment tools for authored diagrams/Office previews, not silently assumed installed.

The files in `examples/` are synthetic **interface examples only**, not official case results:

```sh
python SKILL_DIR/scripts/chart.py --data SKILL_DIR/examples/measurements.csv --spec SKILL_DIR/examples/chart.json --out /app/work/example
python SKILL_DIR/scripts/audit.py --svg /app/work/example/figure.svg --manifest /app/work/example/manifest.json --out /app/work/example/checks.json
```

Expected example outputs: editable `figure.svg`, RGB `figure.png`, vector `figure.pdf`, provenance `manifest.json`, and `checks.json`. Preview and inspect these; they are not proof of performance on official cases.
