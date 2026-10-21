# Extraction Plan Report — Fischertechnik Lab A

## 1. Scope and Data Summary

| Property | Value |
|---|---|
| Source | `eventlog_cleaned.parquet` |
| Activity instances | 192 (576 lifecycle rows) |
| Cases (workpieces) | 18 |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Variants | 9 (uniform mix, 1/9 each) |
| Success rate | 184/192 (95.8%); 8 failures (HTTP 418/401) |
| Observation window | ~53 min (3183 s) |
| Cases excluded from estimation | 4: WF_104_21, WF_108_18, WF_109_16, WF_1107_17 |

---

## 2. Parameter Extractions Required

### 2.1 Service Times (Processing Durations) — **EXTRACT**

**Source**: Compute from `operation_end_time` − `time:timestamp` on `start` lifecycle rows only. Do NOT use `complete_service_time` (includes queueing delay).

**Grouping strategy**:

| Grouping Key | Activities | Rationale |
|---|---|---|
| **Per activity** (pool across identical machine pairs) | `/ov/burn`, `/ov/temper`, `/mm/mill`, `/mm/deburr`, `/mm/drill`, `/sm/sort`, `/sm/transport`, `/wt/pick_up_and_transport`, `/dm/lower`, `/dm/cylindrical_drill`, `/pm/punch_recesses`, `/pm/punch_gill`, `/pm/punch_ribbing`, `/hbw/unload`, `/hbw/store_empty_bucket`, `/hbw/get_empty_bucket`, `/hbw/store`, `/hw/human_review`, `/mm/transport_from_to` | Machine pairs performing the same activity are functionally identical (e.g., mm_1 and mm_2 both perform `/mm/mill`). Pool to increase sample size for sparse data. |
| **Per VGR resource** | `/vgr/pick_up_and_transport` (vgr_1) | vgr_1 handles all subsequent transports (post-release). Distinct routes and distances from vgr_2. |
| **Per VGR resource** | `/vgr/pick_up_and_transport` (vgr_2) | vgr_2 handles first transport from hbw_2, plus intermediate cross-line transports (WF_104, WF_108). |

**Failure handling**: Exclude the 8 failed attempts (HTTP 418/401) from duration estimation. These are retryable — the workpiece re-attempts and eventually succeeds. Track failure rates per activity separately (see §2.4).

**Censored cases**: Exclude all activity instances from the 4 excluded cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17). These are right-censored or incomplete and may have truncated durations.

### 2.2 Inter-Arrival Times — **EXTRACT**

**Source**: `time:timestamp` of `scheduled` transitions for `/hbw/unload` (release activity) across all cases.

**Two-phase model**:

| Phase | Cases | Description |
|---|---|---|
| **Initial burst** | First 8 cases | Near-simultaneous releases within short time windows (burst IAT ~1.6 s within bursts). Extract burst sizes and intra-burst IATs. |
| **Steady-state** | Remaining 9 cases (excluding 4 excluded) | Longer gaps between bursts (gap IAT ~453 s). Extract inter-burst IATs. |

**Exclusions**: Do not include `/hbw/unload` events from the 4 excluded cases in steady-state estimation.

### 2.3 Quantities and Quality Parameters — **EXTRACT (Limited Scope)**

**`quantity` column**: Present in parsed parameters. Extract and summarize per activity to determine if it varies (likely constant=1 for most activities). If constant, note as deterministic and skip distribution fitting.

**`workpiece_size`** (`burn_workpiece_size`): Context-dependent — extract separately by activity:
- At `/ov/burn`: **Categorical and deterministic per variant** (e.g., specific size for each WF variant). Extract as a lookup table (variant → size).
- At drill steps (`/mm/drill`, `/dm/cylindrical_drill`): **Numeric parameter**. Extract values and assess variability.

**`workpiece_thickness`** (`burn_workpiece_thickness`): Categorical (thin/thick). Extract per variant and activity to determine if it varies or is deterministic.

**Quality**: No explicit quality measurement columns beyond success/failure. Quality is binary (success vs. failure). Failure rates extracted separately in §2.4.

### 2.4 Failure Rates — **EXTRACT**

**Source**: 8 failed events (HTTP 418: 7 occurrences, HTTP 401: 1 occurrence).

**Model**: Per-activity failure rates. Treat 418 and 401 as a single unified retry mechanism.

**Extraction**: For each activity that experienced failures, compute:
- Failure count / total attempts at that activity
- Failure type breakdown (418 vs 401)

**Note**: Failed attempts are excluded from duration estimation but included in failure rate calculation. The retry (new `event_id`) is treated as a fresh attempt.

---

## 3. Cases and Events to Exclude

| Category | Cases/Events | Reason |
|---|---|---|
| **Excluded cases** | WF_104_21, WF_108_18, WF_109_16, WF_1107_17 | Right-censored or incomplete; per spec `initial_state.excluded_from_estimation` |
| **Failed attempts** | 8 events (HTTP 418/401) | Excluded from duration estimation; used only for failure rate calculation |
| **No early exits** | N/A | All variants follow canonical warehouse-return sequence; no early exits to exclude |

---

## 4. What to Skip and Why

| Parameter | Decision | Reason |
|---|---|---|
| `planned_operation_time` | **Skip** | Reference only; superseded by actual durations from start-transition events |
| `human_workstation_green_button_pressed` | **Skip** | Already dropped during cleaning; out of simulation scope |
| `hbw_slot`, `use_nfc`, `temper_intensity`, `sorting_machine_ejection_position` | **Skip** | Not simulation-relevant per column mapping |
| Variant-specific routing probabilities | **Skip** | All variants have deterministic routing (probability 1.0 per step) |
| Early exit probabilities | **Skip** | No early exits in any variant (all end at `/hbw/store`) |
| Waiting time distributions | **Skip** | Derived from service times + queueing logic; not extracted directly |
| Resource-specific durations for non-VGR activities | **Skip** | Machine pairs performing the same activity are pooled (identical hardware, same activity) |

---

## 5. Agent Deployment Recommendation

| Sub-Agent | Deploy? | Scope | Key Instructions |
|---|---|---|---|
| **durations-processing-times-agent** | **YES** | All 20 activities | Group by activity (pool identical machine pairs). Separate vgr_1 and vgr_2 for `/vgr/pick_up_and_transport`. Exclude 4 censored cases and 8 failed attempts. Compute duration = `operation_end_time` − `time:timestamp` on `start` rows. |
| **inter-arrival-times-agent** | **YES** | `/hbw/unload` events | Two-phase extraction: (1) initial burst of first 8 cases — extract burst sizes and intra-burst IATs; (2) steady-state — extract inter-burst IATs from remaining releases. Exclude `/hbw/unload` from 4 excluded cases. |
| **quantities-quality-agent** | **YES (limited)** | `quantity`, `workpiece_size`, `workpiece_thickness` | Extract `quantity` per activity (likely constant=1). Extract `workpiece_size` separately: categorical lookup at `/ov/burn` (variant → size), numeric at drill steps. Extract `workpiece_thickness` per variant. Flag deterministic parameters. |
| **distribution-fitting-agent** | **YES** | All extracted durations, IATs, failure rates | Fit distributions to: (1) per-activity service times (pooled machine pairs, separate VGR resources); (2) two-phase inter-arrival times (burst IATs + gap IATs); (3) per-activity failure rates (binomial). Flag sparse samples (<5 observations) for manual review. |

---

## 6. Extraction Order and Dependencies

1. **Service times** → Feed into distribution-fitting-agent
2. **Inter-arrival times** → Feed into distribution-fitting-agent (two-phase)
3. **Quantities/quality** → Feed into distribution-fitting-agent (if non-constant)
4. **Failure rates** → Feed into distribution-fitting-agent (binomial per activity)
5. **Distribution fitting** → Final output: fitted distributions for all parameters

---

## 7. Known Risks and Flags for Modeling Stage

| Risk | Description | Mitigation |
|---|---|---|
| **Sparse samples** | Many activities have ≤5 observations after excluding censored cases and failures | Pool machine pairs; flag for manual review at modeling stage |
| **VGR transport pooling** | Single distribution per VGR resource pools different route distances | Flag for revisit — may need route-specific distributions at modeling stage |
| **Two-phase arrivals** | Burst pattern may not generalize beyond observed window | Model as explicit burst process; validate with sensitivity analysis |
| **Cross-line variant (WF_104)** | Only 1 complete case; vgr_2 used for intermediate transport | Limited data for cross-line transport times; flag for review |
| **Failure rate estimation** | Only 8 failures across 192 instances; per-activity rates may be unreliable | Use Bayesian estimation with informative priors; flag for review |
| **`workpiece_size` at drill steps** | Numeric parameter with potentially few observations | Extract and assess variability; may be deterministic per variant |
