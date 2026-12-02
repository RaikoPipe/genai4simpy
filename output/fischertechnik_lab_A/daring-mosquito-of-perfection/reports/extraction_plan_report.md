# Extraction Plan Report — Fischertechnik Lab A (Phase 3)

## 1. Inputs & data basis

- `work_files/eventlog_cleaned.parquet`: 576 rows, **192 activity instances (attempts)**, 18 cases, 20 activities, 15 resources; window 2021-07-06 15:08:27 → 16:01:31 UTC (~53.1 min).
- Outcomes: **184 successful attempts, 8 failed attempts** (7× HTTP 418, 1× HTTP 401), all retryable (one `event_id` = one attempt; retry = new `event_id` repeating the same activity).
- Service-time source: `actual_duration` on `start` rows only (`operation_end_time − time:timestamp`). `complete_service_time` is **not** a service time (spans scheduled→complete, includes queueing) and is not used.

## 2. Extraction items

### 2.1 Service times (per activity)
- **Sample:** the 184 successful attempts. The 8 failed attempts (418/401) are **excluded from duration samples** — they are not service times; the successful retry's duration is used.
- **Grouping:** per activity. Machine pairs of the same class performing the **same activity** are pooled into one distribution per activity:
  - `/vgr/pick_up_and_transport` (vgr_1 + vgr_2)
  - `/wt/pick_up_and_transport` (wt_1 + wt_2)
  - `/ov/burn` (ov_1 + ov_2)
  - `/mm/drill` (mm_1 + mm_2)
  - `/mm/deburr` (mm_1 + mm_2)
  - `/sm/sort` (sm_1 + sm_2)
  - `/sm/transport` (sm_1 + sm_2)
  - All other activities are single-resource and extracted per activity as-is.
  - **Never pool across different activities.**
- **No per-activity × resource split:** the topology shows no resource-specific behaviour (all units capacity 1; paired units are identical hardware).
- **VGR transport:** a single pooled transport-time distribution for vgr_1 + vgr_2 (identical hardware) — **flagged for revisit at the modeling stage** per binding context.
- **Censoring:** no exclusions — all 184 successful durations are used, including those from the 4 incomplete cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17); their exclusion applies to routing inference only.
- **Failure rates:** per-activity failure rate = failed attempts / total attempts, with 418 and 401 treated as a **single unified retry mechanism** that triggers a re-attempt. Overall ≈ 8/192 ≈ 4.2%.

### 2.2 Arrivals (case releases)
- **Two-phase model (binding):** initial near-simultaneous burst of the **first 8 cases** (burst inter-arrival mean ≈ 1.6 s), followed by **steady-state arrivals** of the remaining 10 cases.
- Per-case release time = earliest `scheduled` timestamp of the case; compute the 17 inter-arrival times and split:
  - **Burst phase:** first 8 cases — modeled as near-simultaneous (no distribution fit; small fixed offsets).
  - **Steady-state:** the 9 inter-arrival times spanning the last 10 cases — fit a distribution (observed gap mean ≈ 377 s). Small sample (n=9) → mandatory distribution review.
- **WF_104_20** (missing first activity): release time proxied by its earliest observed `scheduled` timestamp (second step); assumed to fall inside the initial burst.

### 2.3 Quantities
- `quantity` column: 11 instances (33 rows), values {4, 6, 8, 10} — extract per-activity quantity values/distribution.
- `burn_workpiece_size` is **context-dependent** — extract separately by activity:
  - at `/ov/burn`: **categorical and deterministic per variant** → extract the variant→size mapping, no distribution fitting;
  - at drill steps: **numeric** → extract values/distribution.
- Other sparse parameters (`temper_intensity`, `hbw_slot`, `use_nfc`, `burn_workpiece_thickness`, `sorting_machine_ejection_position`): treated as deterministic per variant/activity — no distribution fitting (sorting ejection remains stochastic uniform over {1,2,3} per spec).

### 2.4 Quality
- **Skipped:** no quality/scrap column exists; all failures are retryable (no scrap, no abandonment).

## 3. What is skipped and why

| Item | Decision | Why |
|---|---|---|
| `complete_service_time` | Not used | Spans scheduled→complete; includes queueing, not service time |
| `planned_operation_time` | Not used | Reference only; actual durations supersede |
| Retry durations (failure→retry gap) | Out of scope | Per topology phase; only per-activity failure rates are extracted |
| Waiting times | Not extracted | Emergent in simulation; control policies already fixed in spec (hbw = activity priority, all other classes FIFO) |
| Routing / step-sequence inference | Not re-done | Completed in Phase 2; the 4 incomplete cases are excluded there only |
| Quality / scrap | Skipped | No quality data; failures are retryable |
| Per-activity × resource service-time split | Skipped | No resource-specific behaviour in topology; identical-hardware pairs pooled per activity |

## 4. Agent Deployment Recommendation

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| durations-processing-times-agent | **Yes** | 192 attempts with start/end exist. Extract 184 successful service times per activity (pooling same-activity machine pairs; VGR pair pooled into one distribution, flagged for revisit); exclude the 8 failed attempts from durations; compute per-activity failure rates (418+401 unified retry mechanism). |
| inter-arrival-times-agent | **Yes** | 18 case releases with a two-phase structure: near-simultaneous burst of the first 8 cases, then steady-state. Fit a distribution to the 9 steady-state inter-arrival times only; model the burst as near-simultaneous. |
| quantities-quality-agent | **Yes (quantities only)** | `quantity` column exists (11 instances, values 4/6/8/10) and `burn_workpiece_size` is context-dependent (categorical per variant at `/ov/burn`, numeric at drill steps). No quality/scrap data → quality part skipped. |
| distribution-fitting-agent | **Yes** | Fit and review all extracted samples. Several activities have very few observations (e.g., `/pm/punch_gill`, `/dm/cylindrical_drill`, `/ov/temper`) and the steady-state arrival sample is n=9 → conservative fits with explicit small-sample flags for the modeling stage. |

## 5. Assumptions (autonomous mode)

1. **WF_104_20 release time** is proxied by its earliest observed `scheduled` timestamp (second step, since the first activity is missing from the log) and assumed to lie inside the initial burst of 8; this introduces a minor late bias on one burst-phase case only (burst phase is not distribution-fitted, so steady-state estimates are unaffected).
2. The VGR pooling rule is extended to **all identical-hardware pairs performing the same activity** (wt_1/wt_2, ov_1/ov_2, mm_1/mm_2, sm_1/sm_2), consistent with the binding rule "pool only machine pairs performing the same activity; never pool across different activities."
3. Per-activity failure rates are computed on small denominators (8 failures over 192 attempts); activities with 0–1 failures are reported as-is with a small-sample caveat rather than pooled across activities (binding context requires per-activity rates).
4. Sparse non-quantity parameters (`temper_intensity`, `hbw_slot`, `use_nfc`, `burn_workpiece_thickness`) are treated as deterministic per variant/activity; no distribution fitting is performed on them.
