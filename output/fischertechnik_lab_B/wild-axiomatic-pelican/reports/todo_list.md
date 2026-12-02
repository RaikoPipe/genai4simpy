# Pipeline TODO — fischertechnik_lab_B / wild-axiomatic-pelican

- [x] Phase 0 — Resume check (all reports + spec sections present; spec consistent with evidence)
- [x] Phase 1 — Data analysis: column mapping report + spec `log_schema`
- [x] Phase 2 — Topology & control logic: topology report + spec `resources`, `variants`, `control_policies`
- [x] Phase 3 — Extraction planning: extraction plan report
- [x] Phase 4 — Parameter extraction: durations, inter-arrivals, quantities/quality, distribution fitting
- [x] Phase 5 — SimPy code generation, verification & evaluation — VERDICT: PARTIAL
      - Contract 25/25 PASS, metamorphic 4/4 PASS, behaviour PARTIAL
      - 3/4 headline KPIs within tolerance (completed cases +13.3%, flow time −6.3%, time in system −8.8%)
      - overlapping_steps_per_case +27.4% (2.002 vs 1.571) — root cause: code defect CONCURRENCY_JOIN="end" (spec mandates "next")
      - Fix not landable this run (no party can write simulation.py or compiler.py); documented in evaluation_report 'Known compiler defect' section
