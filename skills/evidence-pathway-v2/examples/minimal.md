# Synthetic interface example, not an official case

Input: “In a hypothetical system, cytoplasmic protein A inhibits cytoplasmic protein B.” Source identifier demo, paragraph 1. Required: editable SVG, 300-dpi PNG and PDF. No species or experiment is specified.

Expected evidence: two protein records A/B with compartment cytoplasm, species unknown; one directed inhibition A -> B, locator demo paragraph 1. No gene symbols, phosphorylation or downstream effect may be added.

Save the adjacent `minimal.svg` into a working directory and run:

```bash
python scripts/artifact_check.py examples/minimal.svg --out /tmp/pathway-demo --dpi 300
```

Expected illustrative outputs: minimal.png (1800 x 750 pixels), minimal.pdf, export_report.json and the editable input SVG. Export depends on CairoSVG or Inkscape. Inspect the T-bar adjacent to B and live labels. Make a temporary copy changing label A to A1, re-export and confirm that label edit. The helper intentionally leaves visual/scientific checks as not_performed until an agent actually inspects them. For a real case also produce its required result.json, evidence and changes records.
