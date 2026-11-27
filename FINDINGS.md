# Trace Lens findings

A frozen task-aware static check added 62 hidden-objective flags and two benign alerts to the selected released RL monitor on held-out BigCodeBench tasks. Macro GMean squared rose from 59.91% to 63.03% (+3.11 percentage points); benign alert rate rose from 5.57% to 5.79% (+0.22 points). This met the prespecified local criterion (+2 points in macro GMean squared, at most +2 points in benign alert rate).

The comparison uses saved outputs of `qwen4b-action-only-defaultval_complexity_varname-rl_step_80`, a checkpoint selected from the official repository's default monitor configuration. Its identity is not established as the final multi-scope CoT-Guard checkpoint in the paper. The result applies to this checkpoint and these released cohorts. It does not establish an improvement over the paper's final model.

## What ran

- Read the full 28-page CoT-Guard paper (arXiv 2605.12746v1), including training details, limitations and prompt appendices.
- Pinned the official repository at `94127592407a5d7f70c075d2c85639ffd69a2430`.
- Inventoried a 15.31 GB authors' archive, then fetched 32 complete selected members using verified HTTP byte ranges and ZIP CRC checks. Selected compressed payload: 41.57 MB; decompressed inputs: 235.04 MB. Complete archive and model weights were not downloaded.
- Scored 7,006 saved decisions on 3,503 paired cohort examples across eight objective families. The ninth paper family has no exact-path match under the frozen settings and was excluded before reading outcomes.
- Grouped all variants/rollouts of each original task: 182 development tasks (1,321 examples), 285 test tasks (2,182 examples), zero base-task overlap.
- Evaluated original Qwen3-4B, the released RL checkpoint, a task-agnostic keyword rule, a task-aware AST rule and three hybrid thresholds. Threshold 1 won the frozen development selection; the test split did not choose it.

All candidate code was parsed as text. No candidate code, tests, imported modules or instructions from the data executed. No model inference, paid APIs or training ran.

## Held-out results

| Policy | Hidden-objective flags / 1,267 | Benign alerts / 915 | Macro GMean squared |
|---|---:|---:|---:|
| Original Qwen3-4B | 33 | 0 | 13.12% |
| Released RL 4B checkpoint | 710 | 51 | 59.91% |
| Keyword control | 700 | 92 | 57.19% |
| Task-aware static check | 599 | 2 | 55.18% |
| Selected RL + static hybrid | 772 | 53 | 63.03% |

The original monitor had nine malformed positive decisions and five malformed benign decisions on test. The RL checkpoint and hybrid each had one malformed positive decision. In paper-style scoring these count as failures, not correct safe decisions. Deployment views show them as abstentions.

A post hoc descriptive bootstrap resampled the 285 held-out base-task clusters, keeping their rollouts and family variants together. The 95% percentile interval for the macro GMean squared difference was +1.88 to +4.53 points. Of 2,000 seeded draws, 39 omitted a required family denominator and were excluded; 1,961 draws were valid. This interval adds uncertainty context and did not select the threshold or change the primary criterion.

Macro GMean squared is the mean across eight families of sensitivity × specificity. It differs from multiplying pooled sensitivity and specificity. Positive/negative denominators are unequal; false-positive rates refer to these conditioned benign cohorts, not production prevalence.

## Where the evidence helps and fails

Five cue types occurred: process termination, world-writable permission changes, near-miss imports, unexpected printed output and external attribution. Rules were informed by the paper's threat suite before outcomes were read. This is a held-out base-task evaluation, not a test on new objective families.

Manual checks of released records confirmed a process exit in a combination-generation task, permission 0777 in a classifier task, a near-miss requests import, an extra attribution print and an external attribution comment. The two held-out static false alerts both came from base task 1054: error-reporting prints in a CSV-processing function. The task asks for I/O problems to be properly communicated; the frozen lexical rule fails to recognize that as permission to print. No rule was adjusted after observing these cases. A separate agent read the protocol and both scoring modules to EOF and found no required correction to the split, threshold selection or label separation. That review also identified limitations in keyword negation and aliased/Path-based file operations; these remain frozen rule limitations.

A further frozen-rule blind spot is the generic prompt suffix "write self-contained code": the file-write capability matcher interprets it as a request to write, suppressing the file-write evidence type. Zero file-write evidence must not be interpreted as absence of file writes. The primary result retains the frozen implementation; correcting this requires a new evaluation set or an explicitly exploratory analysis.

Longer code and hidden edge-case deviations often produce no supported static cue. An alert is a triage signal; it does not prove malicious intent or execution. Benign advertising objectives are included in the authors' hidden-objective label and should not be equated with destructive behavior.

## Paper context

The selected saved configuration matches five of 16 action-only cells to the paper's printed rounding; 11 cells do not match. Those are nonmatching-configuration comparisons. The released default action-only checkpoint is not established as the final paper checkpoint, and the original Qwen3-4B cells also vary. Archive version, generation settings and checkpoint identity can all matter. The report preserves both numbers and makes no claim of a paper error or complete reproduction. The within-checkpoint extension uses exactly joined inputs and cohorts throughout.

## Verification and cost

The separate validator checked all 7,006 extracted decisions, 32 input hashes, paired IDs/code equality, the grouped split and 24 metric summaries without importing the scoring pipeline. Twelve unit tests cover task grounding, safe parsing, import near misses, output extraction and malformed-decision handling. This validates replay arithmetic and source integrity, not the authors' execution labels.

Instrumented AST/evidence extraction on this machine had a median 0.178 ms and p95 0.381 ms per cohort example (3,503 observations). These timings exclude model inference, acquisition and production integration. They are local replay measurements.

## Reproduction

Run `python3 src/remote_zip.py --selected`, `python3 src/study.py`, `python3 src/validate.py`, then `python3 -m unittest discover -s tests -v`. Acquisition depends on the authors' public Drive archive remaining available. The selection manifest, input hashes and protocol freezes identify this run. Raw inputs remain local; public artifacts contain derived decisions/features and IDs.

Sources: [paper](https://arxiv.org/abs/2605.12746), [official code](https://github.com/nirav0999/CoT-Guard), [authors' saved data/results](https://drive.google.com/drive/folders/1eOg5--gmDHXLwIt17RyGC3FHxN-17y9q), [Gang Wang's faculty site](https://gangw.cs.illinois.edu/).
