# Pipeline Todo List
- [x] Phase 0: Resume check (fresh run — start at Phase 1)
- [x] Phase 1: Data analysis — column mapping report + spec log_schema (576 rows, 18 cases, 20 activities, 15 resources, window ~3183 s)
- [x] Phase 2: Topology & control-logic discovery — topology report + spec resources/variants/control_policies/initial_state/assumptions (15 resources, 9 variants, hbw priority queue, vgr FIFO, open bursty release, retryable failures)
- [x] Phase 3: Extraction planning — extraction plan report (all 4 agents deployed; E1 service times, E2 two-phase arrivals, E3 quantities, E4 failure rates/retry delay, E5 distribution review)
- [x] Phase 4: Parameter extraction — durations (20 activities), inter-arrivals (two-phase primary), quantities/quality, distribution fitting (all finalised; retry_delay 26.53 s added; /sm/sort triang flagged sparse+outlier-dominated)
- [ ] Phase 5: SimPy code generation, verification & evaluation
