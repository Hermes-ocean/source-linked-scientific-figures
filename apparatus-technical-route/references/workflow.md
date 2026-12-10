# Branch-specific execution and verification

## Source inspection
For PDFs run pdftotext -layout, then render relevant pages with pdftoppm and inspect them; extraction may lose subscripts, columns or arrows. OCR only scanned pages and verify numbers against the image. For SVG inspect XML/viewBox/text/groups/markers; for PPTX inspect shapes and relationships with python-pptx if installed and render with supplied tools. Read CSV with declared encoding/delimiter and preserve headers, missing values and units. Do not execute embedded source scripts without inspection.

## Original-preserving edit
1. Copy original to work; hash and preserve the untouched original where allowed.
2. Inventory panels, objects, labels, arrows, legends, scales, measurements and source links.
3. Write a targeted edit map keyed by original object ID. Preserve unrequested panels and chart data.
4. Patch editable original using XML/office tools. Keep viewBox, transforms, styles, markers and clipping paths unless a change requires adjustment. Do not accidentally reorder all layers.
5. If only raster exists, disclose reconstruction. Rebuild required editable components from visible/source evidence; retaining a raster background is acceptable only if clearly reported, never as a claim of fully editable art.
6. Render original and revised using same canvas; compare outside edit regions as well as inside. Record each actual alteration.

## Biological figures
Read the primary biological source for the relevant figure, including caption and methods. Extract biological identities, compartments, activation versus inhibition, causal versus associative links, direction, conditions and organism. Preserve signs and uncertainty. A biological mechanism is not necessarily a temporal workflow. Do not replace microscopy, tissue or molecular structure with arbitrary process boxes. Preserve requested source content; label any conceptual simplification and avoid adding mechanistic certainty.

## Data figures
Load actual source data; maintain an untouched copy and SHA-256. Make a row/column-to-series mapping. Handle missing observations explicitly; verify aggregation and transformations against the workorder. Do not fit or analyze unless requested. Numerical tables underlying the plot should remain available. Use categories/order/log scales/error bars from source instructions, with units and definitions. Check series counts and plotted values against input independently.

## Apparatus and routes
Use actual port locations and supported connectivity. Orthogonal routes should avoid node interiors; put explicit junction dots on joins and avoid arrowheads at arbitrary bends. For a cycle use a dedicated return lane. Distinguish sensing/control lines from physical flows. Number process steps against the original sequence; parallel branches need explicit merge logic if known. Technical stages should expose dependencies and measurable deliverables only when present in source.

## Export recipes (probe tool availability first)
Inkscape: `inkscape figure.svg --export-type=pdf --export-filename=figure.pdf`
PNG: `inkscape figure.svg --export-type=png --export-dpi=300 --export-filename=figure.png`
CairoSVG fallback: `cairosvg figure.svg -o figure.pdf`; for PNG specify output width/height from required physical size. Use installed fonts; inspect glyphs, not just command exit codes.
Check PDF with `pdfinfo`, `pdffonts`, render with `pdftoppm -png -r 150`. PNG inspect via Pillow size/mode; verify requested DPI and pixel dimensions independently. If unsupported export, retain SVG and report partial rather than changing an extension. Save commands and stderr in export-log.txt.

## Evidence ledger fields
ID | kind | displayed content | input path/hash | page/section/row/object ID | source observation | interpretation | confidence | modification
Include edges as well as nodes. Spatial layout may be a design choice rather than a sourced fact: say so. Record legend mapping centrally, including stroke style and arrow semantics. Version generated sources and changes; record human confirmation as pending unless actually obtained.

## Failure recovery
Missing input: enumerate expected/available files, proceed only on supported portions. Conflicting sources: preserve conflict and prioritize explicit workorder/source authority when given. Ambiguous edge: do not guess. Font absent: find installed compatible font, rerender and disclose substitution. Overflow: enlarge canvas/reflow lines or split panels with explicit links, not unreadably shrink everything. Converter failure: inspect stderr and try one available alternative; preserve partials and budget. Check outputs exist and are nonempty before declaring completion.

## Reuse and limits
Version 1.0.0; scripts and example authored for this skill, MIT licensed. Example is synthetic interface documentation only. The helper does not provide scientific extraction, automatic obstacle routing, full typography metrics or biological iconography. The agent must derive and verify these from actual materials. No claimed score or performance improvement is included; actual comparative outcomes come from platform runs.
