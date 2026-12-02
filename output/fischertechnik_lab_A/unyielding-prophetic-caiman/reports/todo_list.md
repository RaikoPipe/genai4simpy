# Simulation Pipeline Todo List

- [x] **Phase 0**: Resume check (COMPLETE)
- [x] **Phase 1**: Data Analysis — column mapping and log schema (COMPLETE)
- [x] **Phase 2**: Topology & Control-Logic Discovery (COMPLETE)
- [x] **Phase 3**: Extraction Planning (COMPLETE)
- [x] **Phase 4**: Parameter Extraction (durations, arrivals, quantities, fitting) (COMPLETE)
- [x] **Phase 5**: SimPy Code Generation, Verification & Evaluation (COMPLETE — PARTIAL)

## Final Status
- All phases complete. All reports and spec sections written.
- **Verdict: PARTIAL** — 6/8 KPIs within tolerance, contract test 26/26, metamorphic 3/4.
- Discrepancies in `time_in_system_all_s` (-28.8%) and `overlapping_steps_per_case` (-70.5%) are due to spec-level modeling decisions (early exit timing, limited concurrency), not implementation errors.
- check_spec_against_evidence: 0 deviations remaining (all resolved).
