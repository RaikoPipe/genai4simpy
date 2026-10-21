# Extraction Plan Report — Fischertechnik Lab A

**Generated:** 2025-07-09
**Data:** `eventlog_cleaned.parquet` (576 rows, 192 activity instances, 18 cases, 9 variants)
**Observation window:** 2021-07-06 15:08:27 → 16:01:51 UTC (~53.4 min)

---

## 1 Extraction Requirements

| Parameter | Needed? | Source Columns | Notes |
|-----------|---------|---------------|-------|
| Service times | **Yes** | `time:timestamp` (start row) → `operation_end_time` (complete row) | 20 activities, 192 instances; compute per activity |
| Arrival process | **Yes** | `time:timestamp` on `scheduled` rows for first activity (`/hbw/unload`) | Bursty pattern: 6 bursts, mean size 2.8, gap IAT ~453s |
| Quantities/Quality | **Yes** | `lifecycle:state` (success/failure), `response_status_code` | 184 success, 8 failure (4.2% failure rate) |
| Distribution fitting | **Yes** | All extracted durations and inter-arrival times | Small sample; use non-parametric fallback where needed |

---

## 2 Sub-Agent Deployment Table

| Sub-Agent | Deploy? | Reason |
|-----------|---------|--------|
| **durations-processing-times-agent** | ✅ Yes | Service times computable from `time:timestamp` (start) and `operation_end_time` (complete). 20 activities × 15 resources with 192 instances. Group by activity (resource is already encoded in activity name, e.g., `/vgr/pick_up_and_transport`). |
| **inter-arrival-times-agent** | ✅ Yes | Bursty arrival pattern identified: 6 bursts of mean size 2.8 cases, gap IAT mean 453s, burst IAT mean 1.6s. Extract inter-arrival times for `/hbw/unload` (first activity) to model the two-phase arrival process (burst IAT + gap IAT). |
| **quantities-quality-agent** | ✅ Yes | Outcome data available: 184 success vs 8 failure across 192 instances. Extract failure rates per activity and per variant. `response_status_code` provides failure classification (418 = precondition, 401 = unauthorized). |
| **distribution-fitting-agent** | ✅ Yes | Required for all extracted parameters. Small sample (18 cases, 192 instances) means many activities have few observations. Fit parametric distributions where sample size permits; use empirical distributions as fallback. |

---

## 3 Grouping Strategy

### 3.1 Service Times

**Group by: Activity** (not activity × resource)

Rationale: Activity names already encode the resource (e.g., `/vgr/pick_up_and_transport`, `/mm/mill`, `/ov/burn`). Each activity maps to exactly one resource in the topology, so grouping by activity is equivalent to grouping by activity × resource. No resource-specific behaviour within an activity is expected.

**Activities to extract (20 total):**

| Activity | Resource | Expected Instances |
|----------|----------|--------------------|
| `/hbw/unload` | hbw_2 | ~18 |
| `/vgr/pick_up_and_transport` | vgr_1 or vgr_2 | ~50+ (repeated in routing) |
| `/hbw/store_empty_bucket` | hbw_2 | ~15 |
| `/ov/burn` | ov_1 or ov_2 | ~15 |
| `/ov/temper` | ov_1 | ~5 |
| `/mm/mill` | mm_1 or mm_2 | ~8 |
| `/mm/deburr` | mm_1 or mm_2 | ~10 |
| `/mm/drill` | mm_1 or mm_2 | ~5 |
| `/sm/sort` | sm_1 or sm_2 | ~6 |
| `/sm/transport` | sm_1 or sm_2 | ~8 |
| `/hw/human_review` | hw_1 | ~12 |
| `/hbw/get_empty_bucket` | hbw_1 | ~12 |
| `/hbw/store` | hbw_1 | 3 (complete cases only) |
| `/wt/pick_up_and_transport` | wt_1 or wt_2 | ~10 |
| `/pm/punch_recesses` | pm_1 | ~2 |
| `/pm/punch_gill` | pm_1 | ~1 |
| `/pm/punch_ribbing` | pm_1 | ~3 |
| `/dm/lower` | dm_2 | ~2 |
| `/dm/cylindrical_drill` | dm_2 | ~2 |
| `/mm/transport_from_to` | mm_2 | ~2 |

**Note:** `/vgr/pick_up_and_transport` appears on both vgr_1 and vgr_2. The activity name is the same but resources differ. Extract service times for this activity **split by resource** (vgr_1 vs vgr_2) since transport distances likely differ between pre-processing (vgr_2) and post-processing (vgr_1) sides.

### 3.2 Arrival Times

**Group by: Case entry** (first `/hbw/unload` per case)

Extract inter-arrival times between consecutive case entries. Model as a two-phase process:
- **Burst IAT:** Time between cases within a burst (mean ~1.6s)
- **Gap IAT:** Time between bursts (mean ~453s)

### 3.3 Quality/Outcomes

**Group by: Activity** and **Variant**

Extract:
- Overall failure rate (8/192 = 4.2%)
- Failure rate per activity
- Failure rate per variant
- Failure type distribution (418 vs 401 status codes)

---

## 4 Cases to Exclude

| Case | Reason | Impact |
|------|--------|--------|
| `WF_104_21` | Right-censored (incomplete at window end) | Excluded from routing; service times for completed activities retained |
| `WF_108_18` | Right-censored (incomplete at window end) | Excluded from routing; service times for completed activities retained |
| `WF_109_16` | Right-censored (incomplete at window end) | Excluded from routing; service times for completed activities retained |

**Policy:** Right-censored cases are excluded from routing estimation and arrival process analysis (their last activity is truncated). However, service times for their **completed** activities are retained for duration estimation, as those durations are not censored.

---

## 5 What to Skip and Why

| Item | Skip? | Reason |
|------|-------|--------|
| Waiting time extraction | **Skip** | Waiting times are not direct simulation parameters. Queue discipline (hbw priority, vgr FIFO) and service time distributions will reproduce waiting behaviour emergently. |
| `complete_service_time` column | **Skip** | Derived metric (includes queueing); service time is computed from start→end timestamps directly. |
| `planned_operation_time` column | **Skip as primary** | Nominal target, not observed. Use as sanity check against extracted service times, not as distribution source. |
| Intra-case concurrency timing | **Skip** | Concurrency patterns are structural (defined in spec), not stochastic parameters. The two concurrent pairs are fixed: `/hbw/store_empty_bucket` \|\| `/ov/burn` and `/hbw/store_empty_bucket` \|\| `/vgr/pick_up_and_transport`. |
| Variant mix estimation | **Skip** | Already set to uniform (1/9) in spec. Small sample (18 cases) makes empirical mix unreliable. |

---

## 6 Extraction Order & Dependencies

```
1. durations-processing-times-agent
   ↓ (service times per activity)
2. inter-arrival-times-agent
   ↓ (arrival process parameters)
3. quantities-quality-agent
   ↓ (failure rates per activity/variant)
4. distribution-fitting-agent
   ↑ (consumes outputs from agents 1–3)
   ↓ (finalized distributions for simulation)
```

Agents 1–3 can run in parallel. Agent 4 depends on all three.

---

## 7 Risk Notes

1. **Very small samples:** Many activities have ≤5 observations. Distribution fitting may be unreliable; empirical distributions may be the only viable option for rare activities (e.g., `/pm/punch_gill`: ~1 observation).
2. **Right-censored cases:** 3 cases excluded from routing but their completed activity durations are still usable.
3. **Failure data sparse:** Only 8 failures across 192 instances. Failure rate estimates per activity will have high variance.
4. **Burst arrivals:** Only 6 bursts observed in 53 minutes. Gap IAT distribution is based on 5 gaps — very limited sample.
