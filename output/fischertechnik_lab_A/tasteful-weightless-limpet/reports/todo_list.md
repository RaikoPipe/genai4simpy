# Pipeline Todo List
- [x] Phase 0: Resume check — all reports/spec sections exist; evaluation_report present but todo showed Phase 5 unchecked → re-verify Phase 5
- [x] Phase 1: Data analysis — column mapping report + spec `log_schema`
- [x] Phase 2: Topology & control-logic discovery — topology report + spec `resources`, `variants`, `control_policies`
- [x] Phase 3: Extraction planning — extraction plan report
- [x] Phase 4: Parameter extraction — durations, inter-arrivals (quantities/quality skipped per plan), distribution fitting
- [x] Phase 5: SimPy code generation, verification & evaluation — DONE (verdict FAIL, documented). Contract 26/26; MR1/MR2/MR4 pass, MR3 FAIL; behaviour PARTIAL. Root cause: compiler-template do_step bug (terminates case on non-retry failure instead of honouring post_failure_policy "skip_and_continue"). Blocker: no available agent can edit the compiler template (isolated pipeline store; fixed-path tools). Exact 2-line fix recorded in evaluation_report §1.4.
