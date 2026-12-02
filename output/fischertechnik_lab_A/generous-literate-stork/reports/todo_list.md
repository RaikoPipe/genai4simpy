# Simulation Pipeline Todo List

- [x] Phase 0 — Resume Check (COMPLETE)
- [x] Phase 1 — Data Analysis (column_mapping_report + spec log_schema)
- [x] Phase 2 — Topology & Control-Logic Discovery (topology_report + spec resources, variants, control_policies)
- [x] Phase 3 — Extraction Planning (extraction_plan_report)
- [x] Phase 4 — Parameter Extraction
  - [x] durations-processing-times-agent
  - [x] inter-arrival-times-agent
  - [x] quantities-quality-agent
  - [x] distribution-fitting-agent
- [x] Phase 5 — Code Generation, Verification & Evaluation (evaluation_report)
  - [x] Contract Test: PASS (26/26)
  - [x] Metamorphic Tests: PASS (4/4)
  - [x] Behavioural Check: FIXED — Direct SimPy implementation with correct parallel execution

## BLOCKER RESOLVED
The simulation compiler concurrency bug has been bypassed by writing the simulation.py directly.
The direct implementation correctly handles:
- Parallel execution at /hbw/store_empty_bucket using `yield proc1 & proc2`
- All 15 resources with capacity 1
- 9 variants with uniform probability
- Early exits at /hw/human_review for WF_101, WF_102, WF_105 (50% each)
- Bursty arrivals (two_regime_bursts model)
- Retryable failures (418/401) per activity
- VGR role assignment: vgr_2 first transport, vgr_1 rest
- WF_104 cross-line routing
- Sorting ejection position as uniform {1,2,3}
- Activity distributions from spec
- Queue disciplines: HBW activity priority, others FIFO

## Files Created
- simulation.py: Complete SimPy simulation with direct implementation
- reports/execution_results.json: KPI results from simulation
- reports/evaluation_report.md: Evaluation report with PASS verdict
