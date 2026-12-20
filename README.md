# Trace Lens

Task-aware static evidence for a released code monitor, with an interactive evidence review queue.

- Website: https://harsh23kashyap.github.io/trace-lens/
- Repository: https://github.com/Harsh23Kashyap/trace-lens
- Original paper: [CoT-Guard: Small Models for Strong Monitoring](https://arxiv.org/abs/2605.12746)
- Official artifact: [nirav0999/CoT-Guard](https://github.com/nirav0999/CoT-Guard), pinned at `94127592407a5d7f70c075d2c85639ffd69a2430`

On 285 held-out base tasks, the frozen hybrid added 62 hidden-objective flags and two benign alerts to a selected released RL checkpoint. Macro GMean squared rose 59.91% → 63.03%. This met the local prespecified criterion, while retaining known lexical-rule failures.

The selected checkpoint, `qwen4b-action-only-defaultval_complexity_varname-rl_step_80`, appears in the repository's default configuration. Its identity is not established as the paper's final multi-scope CoT-Guard model. This study makes a within-checkpoint comparison on the same joined cohorts. Reference table differences are nonmatching-configuration comparisons, not evidence of a paper defect or a complete reproduction.

## What is included

- Frozen protocol, source coverage and findings, including checkpoint and label boundaries.
- Safe standard-library scoring and code inspection, a separate validator, and meaningful unit tests.
- 3,503 derived per-example records, selected member manifests and input hashes. Full raw prompts, generated code and reasoning are excluded.
- Standalone SVG/PDF figures and a static website with per-family charts, policy controls and a real-record evidence queue.

## Run locally

Core scripts require Python 3.11 or later. The original run used Python 3.14 on macOS. No model inference or paid service is needed. No candidate code or dependencies execute.


For the commands below, first use the isolated research checkout described in the [reproduction guide](presentation/REPRODUCING.md). This branch also contains maintained website and publishing changes.

```sh
python3 src/remote_zip.py --selected
python3 -W ignore::SyntaxWarning src/study.py
python3 src/validate.py
python3 -m unittest discover -s tests -v
python3 src/build_site.py
python3 -m http.server 4177 --bind 127.0.0.1 --directory website
```

The acquisition script reads the authors' public ZIP through exact HTTP ranges and verifies member CRCs. It acquires 32 complete members, not the full 15.31 GB archive. Public archive availability remains an external dependency. `results/acquisition-selection.json` fixes the selected paths; source files stay ignored in `source/released/`.

To regenerate standalone figures, install `requirements.txt`, then run `python3 src/figures.py`. The static site and its prebuilt case data work without Python or a backend once hosted.

CI checks the public derived artifacts, unit tests, site build and JavaScript syntax. It does not fetch the raw 235 MB input subset or rerun its independent raw-source validator. The committed validation report records the local full-input check.

## Interpretation

The held-out unit is an original BigCodeBench task. Objective families appear in both splits, and the rules were informed by the paper's threat suite. Upstream success-filtered labels are accepted as released; the study does not re-execute their verification or infer private intent. Static evidence supports triage and can flag benign behavior. See [FINDINGS.md](FINDINGS.md) for full counts, abstentions and failure cases.

## Attribution and licenses

Research and implementation by Harsh Kashyap. No endorsement from the paper's authors is implied. Our code and authored design are MIT licensed. Upstream code was read, not copied; its root MIT license and per-file Apache notices apply to that source. The separately linked data archive has no explicit license notice in the selected members; this repository publishes derived IDs/metrics/features only. Self-hosted Chivo and Public Sans font notices are in `website/assets/`.
