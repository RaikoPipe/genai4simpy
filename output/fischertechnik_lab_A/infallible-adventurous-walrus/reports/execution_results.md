# Execution Results — Fischertechnik Lab A

## Contract Test
**Status: PASSED** (26/26 checks)

All OUTPUT CONTRACT v2 requirements satisfied:
- Importable without side effects
- Required module-level symbols present (run_single_replication, RESOURCE_CAPACITIES, SIMULATION_TIME, ARRIVAL_RATE_SCALE, FAILURES_ENABLED)
- Event-log columns correct (case_id, variant, activity, resource, case_arrival, queue_enter, time:timestamp, operation_end_time, lifecycle:state)
- Numeric times with end >= start
- Reproducibility per seed confirmed
- Resources match RESOURCE_CAPACITIES
- Activity/variant vocabulary matches spec
- No hard-coded observed case IDs, no file I/O, knobs read at call time

**Warnings:** Activities `/dm/cylindrical_drill` and `/mm/transport_from_to` not emitted in seed 1 (rare branches with low-traffic variants WF_1106).

## Metamorphic Tests
**Status: PASSED** (4/4 relations)

| Relation | Description | Status |
|----------|-------------|--------|
| MR1 | +1 capacity at bottleneck vgr_1 must not increase waiting/flow time | Pass (wait: 13.9→5.8s, flow: 548→456s) |
| MR2 | ARRIVAL_RATE_SCALE=1.5 must not decrease cases entered or mean WIP | Pass (entered: 14.3→19.6, WIP: 2.64→3.66) |
| MR3 | FAILURES_ENABLED=False → failure rate 0, flow time not increased | Pass (fail: 0.01→0.0, flow: 548→504s) |
| MR4 | SIMULATION_TIME ×2 → cases entered roughly scales | Pass (14.3→26.9, ratio 1.88x) |

## Behavioural Check (30 replications)
**Status: FAIL** — 4 headline KPIs exceed 20% bias threshold

| KPI | Observed | Sim Mean | 95% PI | Bias | Responsible Spec Element |
|-----|----------|----------|--------|------|-------------------------|
| completed_cases | 3 | 13.2 | [5.5, 19.8] | +341% | `initial_state.wip_at_start: 0` — observed window captures cases started before t0; simulation starts empty |
| wip_at_T | 15 | 2.8 | [0, 6] | -82% | `initial_state.cases_in_progress: []` — no pre-existing WIP seeded |
| failure_rate | 0.042 | 0.016 | [0.005, 0.035] | -61% | `activities[].failure_probability` — spec rates (13.5%, 13.3%, 5.9%) applied per-attempt; observed rate includes systemic failures not captured |
| mean_wip | 7.1 | 2.9 | [1.1, 5.3] | -59% | `initial_state` — cold start vs warm observed system |
| time_in_system_all_s | 660.5 | 531.7 | [393.6, 718.2] | -19.5% | Within tolerance but biased; related to WIP/startup effects |
| release_spacing_median_s | 2.0 | 102.0 | — | — | `arrivals.inter_burst_gap` (lognorm, mean 377s) — long gaps between bursts dominate median |

### Additional Findings
- **Activity coverage**: 94% — rare activities (`/dm/cylindrical_drill`, `/mm/transport_from_to`) missing in some replications due to low-traffic variants
- **Variant mix JSD**: 0.139 — uniform variant probabilities (0.1111 each) vs observed non-uniform distribution
- **Waiting at hbw**: sim 15s vs observed 289s — priority queue discipline may not fully capture observed contention
- **Cycle-time EMD**: 85.8s — substantial distributional difference
- **Arrival EMD**: 380.7s — arrival pattern mismatch (burst timing)

### Root Cause Analysis
The dominant discrepancy is the **cold-start vs warm-system mismatch**. The observed event log window (t0=2021-07-06T15:08:27) captures a system already processing cases, with 15 cases still in progress at the window end. The spec's `initial_state` specifies 0 WIP at start, so the simulation begins empty and completes most cases it starts. This explains:
1. High completed_cases (simulation completes cases; observed window cuts off mid-processing)
2. Low WIP at T (simulation drains; observed has backlog)
3. Low mean WIP (simulation processes cases faster than they arrive from cold start)

The **failure rate** discrepancy may reflect that the observed failure rate includes transient/systemic failures not captured by the per-activity Bernoulli model, or that the spec's failure probabilities (derived from limited data) underestimate the true rate.

The **release spacing** discrepancy reflects the two_regime_bursts model's long inter-burst gaps (lognorm mean 377s) which dominate the median, while the observed data has more frequent small bursts.
