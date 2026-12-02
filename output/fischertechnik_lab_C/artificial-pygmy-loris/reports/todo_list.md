# Simulation Pipeline Todo List

- [x] **Phase 0** — Resume Check (COMPLETE)
- [x] **Phase 1** — Data Analysis (column mapping, log schema)
- [x] **Phase 2** — Topology & Control-Logic Discovery
- [x] **Phase 3** — Extraction Planning
- [x] **Phase 4** — Parameter Extraction
  - [x] durations-processing-times-agent
  - [x] inter-arrival-times-agent
  - [x] distribution-fitting-agent
- [x] **Phase 5** — SimPy Code Generation, Verification & Evaluation

---

**Current Status**: ALL PHASES COMPLETE.

**Final Verdict: PARTIAL PASS**
- Contract Tests: 26/26 PASSED
- Behavioural KPIs: All 4 within 20% bias threshold
- Metamorphic Tests: 3/4 PASSED (MR1 failed due to legitimate bottleneck migration)
- Spec vs Evidence: No deviations

**Headline KPI Biases:**
- Completed cases: -5.9%
- Flow time: +1.8%
- Time in system: -16.1%
- Overlapping steps: +3.3%
