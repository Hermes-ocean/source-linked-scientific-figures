# Biological evidence and diagram semantics

| Input meaning | Representation | Avoid |
|---|---|---|
| A activates B | directed arrow A to B, activation legend | reversing based on sentence order |
| A inhibits B | line terminating with T-bar at B | ordinary arrow merely colored red |
| A binds B | undirected connector or A:B complex with membership links | claiming A causes B |
| A phosphorylates B at S42 | directed modification edge labeled p-S42; optional B state | assuming phosphorylation activates B |
| ubiquitination | edge labeled Ub, specify target/state | assuming degradation absent evidence |
| recruitment | labeled directed edge to recruited component or site | silently treating as activation |
| transport | labeled directed edge across boundary between entity instances | implying transcription or conversion |
| increased transcript after treatment | treatment-to-outcome link qualified as observed association unless causal evidence | direct protein interaction |
| family / complex | explicit family label / grouped members | replacing family with one favored member |
| proposed relation | dashed labeled hypothesis | presenting established mechanism |

Use gene versus protein typography appropriate to the stated organism; do not enforce human uppercase conventions on all species. Preserve the author's label when external normalization cannot be verified. Record species, isoform, state and aliases separately. Same symbol in different species is not the same entity. Separate measurement and mechanism: mRNA fold change does not prove protein activity. A knockdown phenotype can support necessity under tested conditions, not necessarily a direct physical interaction.

An inhibitory relation involving a negative regulator still uses an inhibition edge; do not collapse double negatives unless explicitly requested and disclose the simplification. Feedback cycles must retain signed edges and direction. An unknown sign stays explicitly unknown; an undirected association must not gain an arrow through automatic layout. A missing molecular mediator can be an annotated process node if the source supports the process, never an invented protein.

Evidence precedence: explicit workorder edits govern requested visual changes; actual primary sources govern biological claims. If they conflict, expose both, identify the conflicting element and provide a qualified result instead of silently reconciling them. Captions and methods can constrain an otherwise broad mechanism: cell line, stimulus, time, species and experimental condition should remain in the evidence ledger or caption.

For charts included in a figure request, read the actual table with headers and units, preserve row order or document sorting, retain error-bar definitions and sample sizes as given, and distinguish log scale from log-transformed values. Use editable text, axes and plotted paths. Validate numerical marks against raw values independently of visual inspection. Never use a biological illustration in place of a requested data chart.

Failure triage: missing source -> identify missing file and save supported subset; ambiguous identity -> retain original label and flag; absent relation direction -> non-directional qualified connector; conflicting data -> preserve values and flag conflict; dense layout -> separate panels or use process groups; font failure -> choose installed font and inspect glyphs; export failure -> retain editable source and record renderer error. Every retry should address an observed issue.
