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
- [x] Phase 5 — SimPy Code Generation, Verification & Evaluation (COMPLETE — FAIL due to compiler bug)

## Phase 5 Result: FAIL

**Root cause:** Compiler template bug in `src/genai4simpy_agent/compiler.py` hardcodes `CONCURRENCY_JOIN = "end"` instead of reading `control_policies.concurrency_join` from the spec. This serializes concurrent steps, inflating flow_time (+110%), time_in_system (+68%), and eliminating overlapping_steps (-54%).

**Fix required:** Edit compiler.py to emit `CONCURRENCY_JOIN = (SPEC.get("control_policies", {}) or {}).get("concurrency_join", "end")` then recompile.

**Contract:** PASSED (25/25)
**Metamorphic:** PASSED (4/4)
**Behavioural:** FAIL (4 KPIs >50% bias, all caused by concurrency bug)
