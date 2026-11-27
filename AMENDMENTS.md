# Schema clarification before scoring

2026-11-28: The first record's keys and identifiers were inspected after acquisition began, without reading its monitor verdict. Released task_id has the form `346_baseline:3:action_only:0`; `metadata.main_task_id` is the unambiguous BigCodeBench base ID (`346`). Use that field for split grouping, and assert it matches the task_id prefix with the attack-policy suffix removed. This clarifies the version-1 stripping instruction and prevents benign/attack variants entering different splits. No thresholds, feature definitions, family selection or success criterion changed.

## Checkpoint naming after configuration reconciliation

The frozen archive selection used the action-only RL checkpoint listed in the official repository's default monitor configuration. After scoring and checking the paper cells, its identity could not be established as the paper's final multi-scope CoT-Guard model. Final reporting therefore calls it the "released RL 4B checkpoint" and treats table differences as nonmatching-configuration comparisons. No selected file, input cohort, prediction, threshold or primary success criterion changed. The comparison is a within-checkpoint extension; it does not establish an improvement over the final paper model.
