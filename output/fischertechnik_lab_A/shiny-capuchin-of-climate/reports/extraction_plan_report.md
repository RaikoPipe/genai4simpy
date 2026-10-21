# Extraction Plan Report — Fischertechnik Lab A

**Phase:** 3 — Extraction Planning
**Generated from:** Column mapping report, Topology report, Simulation spec
**Observation window:** 2021-07-06 15:08:27 → 16:01:31 UTC (~53 min, 3183 s)

---

## 1 Extraction Scope

| Parameter | Extract? | Source Columns | Grouping |
|-----------|----------|----------------|----------|
| Service times | ✅ YES | `time:timestamp` (start row) → `operation_end_time` (start row) | Per activity (see §2) |
| Inter-arrival times | ✅ YES | `time:timestamp` on first `scheduled` row per case | Global (all variants) |
| Quantities / Quality | ❌ NO | No quantity or quality columns in dataset | N/A |
| Failure probabilities | ✅ YES | `lifecycle:state` = `failure` per activity instance | Per activity |
| Distribution fitting | ✅ YES | All extracted service times and IATs | Per distribution |

---

## 2 Grouping Strategy

### 2.1 Service Times

**Default: Group by activity name only.**

The simulation spec assigns specific resources to each variant step (e.g., `/ov/burn` on `ov_1` for WF_101, on `ov_2` for WF_104). Therefore, service times should be extracted per activity name, and the simulation will apply them to whichever resource executes that activity in each variant routing.

**Exception — `/vgr/pick_up_and_transport`:** This activity occurs on both `vgr_1` (111 instances) and `vgr_2` (54 instances) across variants. The topology report notes that `_1` resources handle later-stage activities and `_2` resources handle early-stage activities. Transport distances and payloads likely differ between shop-floor halves.

**Recommendation:** Extract `/vgr/pick_up_and_transport` service times grouped by resource (`vgr_1` vs `vgr_2`). All other activities have sufficient instances per resource class to justify single-distribution fitting per activity name.

### 2.2 Activities Requiring Extraction

All 20 activities require service time extraction:

| Activity | Instances | Resource(s) | Notes |
|----------|-----------|-------------|-------|
| `/vgr/pick_up_and_transport` | 165 | `vgr_1`, `vgr_2` | **Split by resource** |
| `/hbw/unload` | 51 | `hbw_2` | Single resource |
| `/hbw/store_empty_bucket` | 45 | `hbw_2` | Single resource |
| `/wt/pick_up_and_transport` | 42 | `wt_1`, `wt_2` | Low count per resource; pool |
| `/hw/human_review` | 42 | `hw_1` | Single resource |
| `/ov/burn` | 39 | `ov_1`, `ov_2` | Low count per resource; pool |
| `/hbw/get_empty_bucket` | 33 | `hbw_1` | Single resource |
| `/mm/deburr` | 27 | `mm_1`, `mm_2` | Low count per resource; pool |
| `/sm/transport` | 27 | `sm_1`, `sm_2` | Low count per resource; pool |
| `/mm/mill` | 18 | `mm_1`, `mm_2` | Low count per resource; pool |
| `/sm/sort` | 18 | `sm_1`, `sm_2` | Low count per resource; pool |
| `/ov/temper` | 15 | `ov_1` | Single resource |
| `/mm/drill` | 12 | `mm_1`, `mm_2` | Low count per resource; pool |
| `/hbw/store` | 9 | `hbw_1` | Terminal activity |
| `/dm/lower` | 6 | `dm_2` | Single resource, very low count |
| `/pm/punch_recesses` | 6 | `pm_1` | Single resource, very low count |
| `/mm/transport_from_to` | 6 | `mm_2` | Single resource, very low count |
| `/dm/cylindrical_drill` | 6 | `dm_2` | Single resource, very low count |
| `/pm/punch_ribbing` | 6 | `pm_1` | Single resource, very low count |
| `/pm/punch_gill` | 3 | `pm_1` | Single resource, very low count |

**Low-count warning:** Activities with ≤6 instances (`/dm/lower`, `/pm/punch_recesses`, `/mm/transport_from_to`, `/dm/cylindrical_drill`, `/pm/punch_ribbing`, `/pm/punch_gill`) have insufficient data for reliable distribution fitting. The distribution-fitting-agent should flag these and consider using the nominal `planned_operation_time` as a fallback or pooling with similar activities on the same resource.

### 2.3 Failure Probabilities

Extract per activity: count of `lifecycle:state` = `failure` divided by total instances.
- Overall failure rate: 8/192 = 4.2%
- 7 failures are HTTP 418 (precondition not met), 1 is HTTP 401 (unauthorized)
- Failed instances are retried; retries appear as new activity instances
- Model failures as a Bernoulli trial per activity attempt with activity-specific probability

---

## 3 Cases to Exclude

| Case ID | Reason | Impact |
|---------|--------|--------|
| `WF_104_21` | Right-censored (cut by window end) | Exclude from routing and service time estimation |
| `WF_108_18` | Right-censored (cut by window end) | Exclude from routing and service time estimation |
| `WF_109_16` | Right-censored (cut by window end) | Exclude from routing and service time estimation |

**Include:** All 12 incomplete interior cases (early exits) — these represent real process terminations and their activity instances are valid for service time estimation.

**Include:** Failed activity instances and their retries — both provide valid service time observations (failed attempts still consume resource time).

---

## 4 What to Skip and Why

| Extraction | Decision | Reason |
|------------|----------|--------|
| Quantities / Quality | **SKIP** | No batch size, quantity, or quality columns exist in the dataset. Each case processes a single workpiece. |
| Queue time distributions | **SKIP** | Queue times are dominated by extraneous waiting (hand-off/transport delays), not resource contention. Only `hbw` and `vgr` have meaningful contention; queue discipline is already specified in control_policies. |
| Variant-specific service times | **SKIP** | Insufficient per-variant data (most variants have 1-2 cases). Pool all instances of each activity across variants. |
| Resource-specific service times (except `vgr`) | **SKIP** | Most activities have too few instances per resource to fit separate distributions. The spec already maps activities to specific resources per variant. |

---

## 5 Agent Deployment Recommendation

### 5.1 Deployment Table

| Sub-Agent | Deploy? | Reason |
|-----------|---------|--------|
| `durations-processing-times-agent` | ✅ YES | Service times calculable from `time:timestamp` → `operation_end_time` on `start` rows. 192 activity instances available. |
| `inter-arrival-times-agent` | ✅ YES | 17 case releases observed. Bursty pattern (6 bursts, mean size 2.8) requires IAT extraction. |
| `quantities-quality-agent` | ❌ NO | No quantity or quality columns in dataset. Single workpiece per case. |
| `distribution-fitting-agent` | ✅ YES | Required to review and finalize distributions for all extracted service times and IATs. |

### 5.2 Execution Order

1. **`durations-processing-times-agent`** — Extract service times per activity (with `/vgr/pick_up_and_transport` split by resource). Extract failure probabilities per activity.
2. **`inter-arrival-times-agent`** — Extract inter-arrival times from case release timestamps. Characterize burst pattern (burst sizes, gap durations).
3. **`distribution-fitting-agent`** — Fit distributions to all extracted service times and IATs. Handle low-count activities with fallback strategies. Validate against `planned_operation_time` nominal values.

### 5.3 Dependencies

- `distribution-fitting-agent` depends on outputs from both `durations-processing-times-agent` and `inter-arrival-times-agent`
- `durations-processing-times-agent` and `inter-arrival-times-agent` can run in parallel

---

## 6 Assumptions

1. **Service time calculation:** Use `operation_end_time` − `time:timestamp` on the `start` row only. This captures the actual processing duration excluding queueing delay.
2. **Pooling across variants:** Service times are pooled across all variants for each activity name, assuming variant differences don't significantly affect processing duration.
3. **Low-count activities:** Activities with ≤6 instances will use `planned_operation_time` as a reference and may be modeled with fixed or simple distributions (e.g., deterministic or narrow uniform) rather than complex fitted distributions.
4. **Failure modeling:** Failed instances are included in service time estimation (they consumed resource time). Failure probability is modeled separately as a Bernoulli parameter per activity.
5. **Retries:** Retry instances are treated as independent observations. No special handling for retry vs first-attempt durations.
6. **Arrival process:** The bursty release pattern (bursts of 1-8 cases separated by long gaps) will be modeled as a compound process: burst arrival times + intra-burst spacing.
7. **Right-censored cases:** The 3 right-censored cases are excluded from all estimations. Their activity instances are not used for service time or routing estimation.
