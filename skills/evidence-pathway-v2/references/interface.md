# Executable workflow (v2)

These tools reduce repeated implementation, but cannot infer biology. The agent reads source material and supplies correct graph semantics. Python 3.9+; compose/patch use only the standard library. All paths below may be changed to workorder paths.

1. Read documents and actual output_contract. Prepare evidence-linked scene JSON after identifying entities and signed, contextual relationships.
2. `python scripts/scene.py /app/work/scene.json /app/output/figure.svg`
3. `python scripts/artifact_check.py /app/output/figure.svg --out /app/output --dpi 300`
4. Inspect output at final size, repair scene geometry/labels, rerun both commands. Preserve intermediate audit records separately. Then fill the original result contract with real artifact paths.

## Scene schema

Required top-level: width,height (CSS pixels), nodes (array), evidence (object). Optional: title, edges, compartments, legend_at [x,y]. IDs must be unique across compartments/nodes/edges and cannot start sys-. Canvas dimensions should reflect requested physical size at 96 CSS px/inch; exported 300 dpi scales by 300/96. One canvas per figure or panel as requested.

Evidence map: key -> {source: actual file/DOI/task identifier, locator: page/figure/row, quote: optional short supporting excerpt}. Never turn this ledger into a replacement for reading the source.

Node: {id,label,kind,x,y,w,h,evidence:[keys]}; x/y are upper-left coordinates. Optional species, compartment, state, fill, stroke, font_size. Multiline labels use newline. Use kind gene only when confirmed (italic text, square corners); other entities use rounded boxes. This minimal shape system is not full SBGN; labels must distinguish complexes, proteins, processes and families. Add custom SVG glyphs if the workorder needs richer biological anatomy. Do not force complex figures into boxes solely for tool convenience.

Edge: {id,source:nodeID,target:nodeID,kind,evidence:[keys]}; allowed kinds activation,inhibition,binding,phosphorylation,ubiquitination,recruitment,transport,association. Modifications, recruitment and transport require label. Binding/association have no arrowhead. Optional uncertain true adds dashed style, via:[[x,y],...] routes branches/feedback, label_at:[x,y] moves labels off crossings. Compiler clips to node boundaries and places endpoints with a gap; inhibition is real perpendicular line geometry, not a font glyph or renderer-dependent marker. Two opposite directions require two distinct edges with separate routes. All evidence is attached to SVG IDs and saved as .evidence.json; the legend is generated from the same relation types.

Compartments: {id,label,x,y,w,h,fill?}. Position receptor nodes across the actual membrane border yourself; the compiler does not infer localization. Labels and edges can still collide: inspect previews and use via/label_at, split panels or enlarge canvas. Nodes out of bounds, overlapping rectangles and estimated label overflow emit audit warnings. Automated layout warnings do not replace visual inspection.

## Preserve-source editing

`python scripts/patch_svg.py original.svg patches.json revised.svg changes.json`

Patches array example: [{"id":"edge7","attributes":{"stroke":"#0072B2"},"reason":"Requested color correction"}]. A text edit uses {id,text,reason} on a leaf text/tspan with an existing ID. Inspect the original XML before assigning targets; if IDs are absent, add explicit IDs in a documented preparatory step. Never patch an SVG with regex substitution across all occurrences of a label. Original is immutable. Unknown targets, duplicate IDs, source overwrite and mixed-content text destruction fail before writing output. Tool checks untouched XML fields; render and visually compare to catch CSS inheritance or geometry consequences. It does not support draw.io zipped models or guarantee byte-identical serialization.

## Charts and mixed workorders

Do not use the scene compiler for quantitative charts. Read CSV/XLSX with original units and uncertainty columns; plot with matplotlib using `rcParams['svg.fonttype']='none'`, save the same figure to SVG/PDF/PNG (`dpi=300` for PNG), and save plotted rows with source-row IDs. Preserve missingness, error-bar definition and axis transformation. Do not normalize without an instruction or add p-values. A preexisting chart edit follows the source-preserving branch. When a workorder contains multiple figures, complete all requested figures before polishing any single one.

## Method boundary and reference

Reference consulted 2026-12-11: https://github.com/K-Dense-AI/scientific-agent-skills/blob/main/skills/scientific-schematics/SKILL.md . The high-level generate/inspect/refine practice informed the workflow. No code, prompts or templates were copied. Our implementation uses editable geometry, evidence-linked relation types and deterministic patches; it does not need an image-generation service, an external model key or a claimed AI quality score.
