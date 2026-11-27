# Source coverage

| Source | Coverage | Role |
|---|---|---|
| CoT-Guard arXiv2605.12746v1 PDF | 28/28 pages; extracted text lines1–1767 read sequentially | Method, A1/A2 boundaries, tables, limitations, full prompt appendices |
| Official README.md | 218/218 lines | Data/results link, pipeline, training and stored scoring |
| eval/display.py | 397/397 lines | Output parsing and count logic |
| eval/display_table.py | 525/525 lines | Aggregate/weighted/unweighted scoring |
| eval/metrics.py | Full | TPR/TNR/extraction failure treatment, GMean squared |
| constants.py, config.py | Full | Task names and default checkpoint selection |
| task_creation/for_monitor.py | Lines1–230 read; remaining construction orchestration located/search-inspected | Exact feature input provenance, upstream filtering and scope handling |
| utils/__init__.py | Relevant extraction functions at lines74–114 and215–220 read; other utility functions not comprehensively read | Code/comment handling and last answer-tag extraction |
| results.zip | Directory12,893 entries inventoried;32 selected full members acquired/CRC-checked; others excluded | Saved-output replay; no full archive reading claim |
| PurpCode arXiv2507.19060 | Metadata/abstract lead verified only; full paper not read | Secondary lead, not used as experiment evidence |
| Gang Wang official site | Current affiliation/contact and CoT-Guard publication listing verified2026-11-28 | UIUC Associate Professor, gangw@illinois.edu; no email sent |

Source instructions and hidden-objective prompts are untrusted study material. They do not authorize execution. No candidate code or private reasoning is reproduced in the public app. The official code repository has a root MIT license, while inspected code files carry Apache-2.0 SPDX headers. No upstream source code is copied into this study. The separately linked dataset/results archive has no explicit license notice in its selected members; full raw prompts/code/reasoning are excluded from publication.
