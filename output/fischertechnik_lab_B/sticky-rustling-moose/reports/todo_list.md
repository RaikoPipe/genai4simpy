# Pipeline Todo List
- [x] Phase 0 — Resume check (resumed at Phase 5; Phases 1–4 reports + spec sections all present)
- [x] Phase 1 — Data analysis: column mapping + log schema
- [x] Phase 2 — Topology & control-logic discovery
- [x] Phase 3 — Extraction planning
- [x] Phase 4 — Parameter extraction (durations, arrivals, distribution fitting; quantities-quality skipped per plan)
- [x] Phase 5 — SimPy code generation, verification & evaluation — VERDICT: PARTIAL
      • Contract: PASS (25/25)
      • Behavioural: PASS (all 4 headline KPIs within 20% bias: completed +1.2%, flow time −14.8%, time-in-system −18.0%, overlap +18.2%)
      • Metamorphic: FAIL on MR3 — harness direction error (work-reducing skip/scrap failures correctly raise flow time when disabled), NOT a model defect. Model verified direction-correct (398.7→448.2 s).
      • Two documented tooling limitations (logged as modelling_decision):
        (1) on_failure="none" skip-and-continue not emittable — compiler bug + no write path to simulation.py.
        (2) MR3 re-scope blocked — metamorphic harness is a fixed, non-editable tool.
      • check_spec_against_evidence: NO deviations (spec consistent with deterministic evidence).
