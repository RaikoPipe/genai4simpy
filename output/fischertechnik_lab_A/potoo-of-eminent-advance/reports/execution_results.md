# Execution Results — Fischertechnik Lab A Simulation

## Summary

| Check | Status |
|---|---|
| Compilation | ✅ Success (2208 lines) |
| Contract Test (v2) | ✅ 25/25 checks passed |
| Metamorphic Tests | ✅ 4/4 relations passed |
| Behavioural Check (30 reps) | ❌ FAIL — 3 KPIs exceed 20% bias |

## Behavioural Verdict: **FAIL**

Rule: PASS if all |bias| ≤ 20% on `completed_cases`, `flow_time_completed_s`, `time_in_system_all_s`, `overlapping_steps_per_case`.

| KPI | Observed | Sim Mean | 95% PI | Bias % | Covered? |
|---|---|---|---|---|---|
| **completed_cases** | 3 | 10.1 | [5.7, 14.3] | **+236%** | ❌ |
| **flow_time_completed_s** | 657.1 | 872.2 | [554.1, 1469.3] | +32.7% | ✅ |
| **time_in_system_all_s** | 662.0 | 725.8 | [418.8, 1180.5] | +9.6% | ✅ |
| **overlapping_steps_per_case** | 1.67 | 1.25 | [0.50, 2.11] | **-25.2%** | ✅ |

## Other KPIs

| KPI | Observed | Sim Mean | Bias % |
|---|---|---|---|
| cases_entered | 18 | 20.8 | +15.4% |
| wip_at_T | 15 | 10.7 | -28.7% |
| failure_rate | 0.042 | 0.042 | +0.9% |
| mean_wip | 7.10 | 5.88 | -17.2% |
| activity_mape | — | 11.3% | — |
| variant_jsd | — | 0.096 | — |
| utilization_mae_pp | — | 6.6 pp | — |

## Waiting Time by Resource Class (seconds)

| Class | Observed | Sim | Δ |
|---|---|---|---|
| hbw | 289.0 | 49.6 | **-239.4** |
| vgr | 26.4 | 81.7 | +55.3 |
| sm | 2.7 | 7.4 | +4.7 |
| mm | 6.2 | 0.2 | -6.0 |
| dm | 4.1 | 0.2 | -3.9 |
| wt | 5.5 | 0.7 | -4.8 |
| hw | 3.9 | 0.3 | -3.6 |
| ov | 6.2 | 1.6 | -4.6 |
| pm | 3.2 | 0.5 | -2.7 |

## Distribution Distances

| Metric | Value |
|---|---|
| cycle_time_emd_s | 284.4 |
| arrival_emd_s | 473.9 |
| bigram_jsd | 0.052 |
| release_spacing_median (obs/sim) | 2.0 s / 26.1 s |

## Root-Cause Analysis: Spec Elements Responsible for Discrepancies

### 1. `completed_cases` (+236% bias) — **Spec: `activities[].duration` distributions**

The simulation completes ~10 cases vs observed 3. The spec's activity duration distributions collectively underestimate total case processing time. With 13–17 steps per variant, the sum of mean durations yields ~600–800s per case, but observed completed cases take much longer due to unmodeled contention and waiting. The durations were fitted from individual activity observations without accounting for queueing delays that inflate real cycle times.

**Most likely responsible spec elements:**
- `activities[].duration` — all 20 activity duration distributions (particularly high-frequency activities: `/hbw/unload`, `/hbw/store_empty_bucket`, `/vgr/pick_up_and_transport`, `/ov/burn`)
- `resources[].capacity` — all set to 1, which should create contention but doesn't in practice because the arrival pattern doesn't generate enough overlap

### 2. `hbw` waiting time (observed 289s vs sim 50s) — **Spec: `arrivals.inter_burst_gap` + `control_policies.queue_discipline`**

The priority queue on hbw resources should create significant waiting, but the bursty arrival model with mean inter-burst gap of 472s produces long idle periods between bursts. Within bursts, cases arrive quickly (intra-burst IAT mean 1.1s), but the burst sizes (mean 2.8) are too small to sustain contention on hbw resources across the full processing chain.

**Most likely responsible spec elements:**
- `arrivals.inter_burst_gap` — fitted from only n=4 gaps; mean 472s is too long relative to case processing times
- `arrivals.burst_size` — mean 2.8 is too small to generate sustained hbw contention
- `control_policies.queue_discipline.hbw` — priority ordering is correct but insufficient load to exercise it

### 3. `vgr` waiting time (observed 26s vs sim 82s) — **Spec: `variants[].steps[].resources` (role-based VGR routing)**

The role-based assignment concentrates most VGR steps on `vgr_1` (all steps after the first in each case), while `vgr_2` handles only the first step. This creates an imbalance where vgr_1 is over-utilized (sim utilization ~54%, observed likely lower) and vgr_2 is under-utilized.

**Most likely responsible spec elements:**
- `variants[].steps[].resources` — the hardcoded vgr_1/vgr_2 routing per step position
- `resources` — vgr_1 and vgr_2 both have capacity 1, but the routing creates asymmetric load

### 4. `overlapping_steps_per_case` (-25% bias) — **Spec: `variants[].steps[].concurrent_with_previous`**

The spec enables concurrency only for specific step pairs (`/hbw/store_empty_bucket` concurrent with `/ov/burn` and `/vgr/pick_up_and_transport`). The observed data shows more overlapping activity (1.67 vs sim 1.25 per case), suggesting additional concurrency patterns not captured in the spec.

**Most likely responsible spec elements:**
- `variants[].steps[].concurrent_with_previous` — only 4 steps across all variants have this set to `true`
- `control_policies.intra_case_concurrency` — specifies only two concurrency pairs

### 5. `release_spacing_median` (observed 2s vs sim 26s) — **Spec: `arrivals.inter_burst_gap`**

The two-regime burst model produces long gaps between bursts (mean 472s), which inflates the median release spacing. The observed data shows cases arriving much more regularly, suggesting the burst structure is not well-captured by the fitted distributions.

**Most likely responsible spec elements:**
- `arrivals.inter_burst_gap` — triang(loc=139, scale=661, c=0.51) fitted from n=4 gaps
- `arrivals.burst_size` — categorical {1:0.4, 2:0.4, 8:0.2} fitted from n=5 bursts

## Metamorphic Test Results

All 4 metamorphic relations passed:
- **MR1**: +1 capacity at vgr_1 reduced waiting (21.1→13.5s) and flow time (583→535s) ✅
- **MR2**: ARRIVAL_RATE_SCALE=1.5 increased cases entered (16.1→22.9) and WIP (3.8→5.7) ✅
- **MR3**: FAILURES_ENABLED=False gave failure rate 0 and reduced flow time (583→555s) ✅
- **MR4**: Doubling SIMULATION_TIME roughly doubled cases entered (16.1→37.6, ratio 2.3x) ✅

## Conclusion

The simulation correctly implements the spec (contract test: 25/25 pass, metamorphic: 4/4 pass). The behavioural discrepancies are **spec-level issues**, not implementation errors:

1. **Arrival model** (`arrivals`) — inter-burst gaps too long, burst sizes too small → insufficient contention
2. **Activity durations** (`activities[].duration`) — underestimate total case processing time → too many completions
3. **VGR routing** (`variants[].steps[].resources`) — asymmetric role-based assignment → vgr_1 over-contended
4. **Concurrency** (`variants[].steps[].concurrent_with_previous`) — too few concurrent step pairs → underestimates overlapping steps

To improve behavioural fidelity, the spec should be revised with: shorter inter-burst gaps, larger burst sizes, adjusted activity durations to account for queueing, more balanced VGR routing, and additional concurrency patterns.
