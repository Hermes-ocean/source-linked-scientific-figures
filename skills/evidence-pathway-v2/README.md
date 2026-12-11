# Evidence Pathway 2.0

Reusable, source-grounded biological diagrams and source-preserving SVG edits. Load SKILL.md in an agent; give it actual source files, a drawing/edit request and an output contract. The agent handles biological interpretation; included tools make geometry, provenance and local edits reproducible.

## Minimal runnable workflow

Python 3.9+ is required. Scene generation, patching and self-tests use only the standard library. Export requires CairoSVG and its native Cairo dependency, Inkscape CLI, or PyMuPDF. A practical headless setup is `python -m pip install pymupdf`. Tested locally with Python 3.15 / PyMuPDF 1.28.2; older Python environments should use a compatible dependency wheel. No external API keys are needed.

```bash
python scripts/scene.py examples/branch.json /tmp/pathway/branch.svg
python scripts/artifact_check.py /tmp/pathway/branch.svg --out /tmp/pathway --dpi 300
python scripts/selftest.py /tmp/pathway-tests
```

The example is synthetic and carries no biological discovery claim. Expected files include editable SVG, evidence JSON, audit JSON, PDF, PNG and export report. Output PNG for the 900×580 CSS-pixel example is approximately 2813×1813 pixels at 300 dpi; PDF is 675×435 points. Inspect the rendered outputs. `visual_check: not_performed` in the program's report correctly means the script itself cannot visually judge the figure.

Read references/interface.md for scene and edit interfaces, source/format limitations, chart routing and method attribution; references/semantics.md for biological judgment rules. The methods were independently implemented. No official case answers or formal test results are included.

## Verification and limits

The local synthetic suite passed 12 functional checks: branch/feedback composition, reproducibility, distinct signed-edge geometry, missing evidence rejection, unknown endpoint rejection, duplicate identity rejection, unlabeled modification rejection, immutable original, untouched XML field preservation, overwrite/unknown-edit rejection, escaped labels and cross-compartment transport (some are combined in one test). Exported example PNG/PDF and visual inspection were also completed. These checks do not establish a benchmark score or scientific truth. The agent must verify source interpretation, data mapping, required figure coverage and visual legibility at runtime.

New in v2: evidence-linked scene compiler, explicit endpoint geometry, generated relation legend, source-preserving patch tool, functional tests and headless export fallback with physical-size normalization. Original v1 received 61.67/100; v2 has not yet been officially evaluated at the time of authoring. No score increase is asserted. License: MIT. Maintain by reproducing self-tests and exports after changing helper code.
