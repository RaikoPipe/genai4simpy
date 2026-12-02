# Pipeline Todo List
- [x] Phase 0: Resume check
- [x] Phase 1: Data analysis — column mapping + log schema
- [x] Phase 2: Topology & control-logic discovery
- [x] Phase 3: Extraction planning
- [x] Phase 4: Parameter extraction
  - [x] durations-processing-times-agent (spec `activities`)
  - [x] inter-arrival-times-agent (spec `arrivals`)
  - [x] quantities-quality-agent — SKIPPED per plan
  - [x] distribution-fitting-agent (finalised `activities` + `arrivals`)
  - [x] variants revision (uniform 2/18 mix)
  - [x] REVISION: raw failure probabilities (Laplace dropped) + early exits (12 mid-process terminations)
- [ ] Phase 5: SimPy code generation, verification & evaluation
  - [x] Run 1: FAIL (contract 25/25, metamorphic 4/4, behavioural FAIL — no early exits + Laplace failure inflation)
  - [ ] Run 2: re-evaluate against revised spec (raw failures + early exits)

## Decisions logged (autonomous mode)
- Retry policy: retry same activity as new instance (418 and 401) — context_file
- Thin cells: class-level pooling, planned_operation_time as anchor — tool_evidence
- vgr_1/vgr_2: pooled for service time — tool_evidence
- Burst arrivals: model as real; fitted gap distribution provisional — self_answered
- Failure smoothing: Laplace (f+1)/(n+2) — self_answered [SUPERSEDED: raw frequencies, tool_evidence]
- hbw priority: hbw_2 priority dispatch, hbw_1 FIFO — tool_evidence
- Early exits: model 12 mid-process terminations (per-variant prob + terminal step); 3 right-censored kept as censoring — tool_evidence
- check_spec_against_evidence: no deviations (final)
