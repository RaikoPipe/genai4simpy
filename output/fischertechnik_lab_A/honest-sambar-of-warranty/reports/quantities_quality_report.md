# Quantities & Quality Report — Fischertechnik Lab A

## 1. Overview

| Attribute | Value |
|-----------|-------|
| Source | `eventlog_cleaned.parquet` (576 rows, 192 activity instances, 18 cases) |
| Activities analysed | 20 distinct |
| Quantity column | Parsed from `parameters` string-dict |
| Failure source | `lifecycle:state` (success/failure) + `response_status_code` (200/401/418) |
| Overall success rate | 184/192 (95.8%) |
| Overall failure rate | 8/192 (4.2%) |

---

## 2. Quantity Extraction

### 2.1 Summary

The `quantity` column is **not present for all activities**. It appears only for 5 activities (11 instances out of 192). The remaining 15 activities have no quantity parameter, implying **quantity = 1** (single workpiece per operation).

### 2.2 Activities with Explicit Quantity (variant-dependent constants)

| Activity | Variant(s) | Quantity | Instances | Notes |
|----------|-----------|----------|-----------|-------|
| `/dm/cylindrical_drill` | WF_1106 | **4** | 2 | Constant within variant |
| `/mm/drill` | WF_102 | **6** | 2 | Variant-dependent |
| `/mm/drill` | WF_108 | **4** | 1 | Variant-dependent |
| `/mm/drill` | WF_1107 | **6** | 1 | Variant-dependent |
| `/pm/punch_gill` | WF_104 | **8** | 1 | Single observation |
| `/pm/punch_recesses` | WF_103 | **6** | 2 | Constant within variant |
| `/pm/punch_ribbing` | WF_109 | **6** | 1 | Variant-dependent |
| `/pm/punch_ribbing` | WF_1107 | **10** | 1 | Variant-dependent |

### 2.3 Activities with Implicit Quantity = 1

| Activity | Instances |
|----------|-----------|
| `/dm/lower` | 2 |
| `/hbw/get_empty_bucket` | 11 |
| `/hbw/store` | 3 |
| `/hbw/store_empty_bucket` | 15 |
| `/hbw/unload` | 17 |
| `/hw/human_review` | 14 |
| `/mm/deburr` | 9 |
| `/mm/mill` | 6 |
| `/mm/transport_from_to` | 2 |
| `/ov/burn` | 13 |
| `/ov/temper` | 5 |
| `/sm/sort` | 6 |
| `/sm/transport` | 9 |
| `/vgr/pick_up_and_transport` | 55 |
| `/wt/pick_up_and_transport` | 14 |

### 2.4 Quantity Modelling Recommendation

- **15 activities**: Deterministic quantity = 1
- **5 activities**: Deterministic quantity per variant (not stochastic)
  - `/mm/drill`: 4 (WF_108) or 6 (WF_102, WF_1107)
  - `/pm/punch_ribbing`: 6 (WF_109) or 10 (WF_1107)
  - Others are constant within their single observed variant

**No activity has a stochastic quantity distribution.** All quantities are deterministic constants, either implicit (1) or explicit (variant-dependent).

---

## 3. Quality / Failure Rate Extraction

### 3.1 Overall Failure Summary

| Metric | Value |
|--------|-------|
| Total attempts | 192 |
| Successful completions | 184 |
| Failed attempts | 8 |
| Overall failure rate | **4.2%** |
| HTTP 418 (precondition) | 7 failures |
| HTTP 401 (authentication) | 1 failure |

### 3.2 Per-Activity Failure Rates

| Activity | Attempts | Failures | Failure Rate | Status Codes |
|----------|----------|----------|-------------|--------------|
| `/hbw/store_empty_bucket` | 15 | 2 | **13.3%** | 418, 418 |
| `/vgr/pick_up_and_transport` | 55 | 5 | **9.1%** | 418, 418, 418, 418, 418 |
| `/hbw/unload` | 17 | 1 | **5.9%** | 401 |
| `/dm/cylindrical_drill` | 2 | 0 | 0.0% | — |
| `/dm/lower` | 2 | 0 | 0.0% | — |
| `/hbw/get_empty_bucket` | 11 | 0 | 0.0% | — |
| `/hbw/store` | 3 | 0 | 0.0% | — |
| `/hw/human_review` | 14 | 0 | 0.0% | — |
| `/mm/deburr` | 9 | 0 | 0.0% | — |
| `/mm/drill` | 4 | 0 | 0.0% | — |
| `/mm/mill` | 6 | 0 | 0.0% | — |
| `/mm/transport_from_to` | 2 | 0 | 0.0% | — |
| `/ov/burn` | 13 | 0 | 0.0% | — |
| `/ov/temper` | 5 | 0 | 0.0% | — |
| `/pm/punch_gill` | 1 | 0 | 0.0% | — |
| `/pm/punch_recesses` | 2 | 0 | 0.0% | — |
| `/pm/punch_ribbing` | 2 | 0 | 0.0% | — |
| `/sm/sort` | 6 | 0 | 0.0% | — |
| `/sm/transport` | 9 | 0 | 0.0% | — |
| `/wt/pick_up_and_transport` | 14 | 0 | 0.0% | — |

### 3.3 Failure Details

| event_id | Case | Activity | Resource | Status | Variant |
|----------|------|----------|----------|--------|---------|
| 2473 | WF_103_29 | /hbw/store_empty_bucket | hbw_2 | 418 | WF_103 |
| 2513 | WF_103_29 | /vgr/pick_up_and_transport | vgr_1 | 418 | WF_103 |
| 2536 | WF_104_20 | /vgr/pick_up_and_transport | vgr_1 | 418 | WF_104 |
| 2541 | WF_1106_21 | /vgr/pick_up_and_transport | vgr_1 | 418 | WF_1106 |
| 2575 | WF_105_22 | /hbw/store_empty_bucket | hbw_2 | 418 | WF_105 |
| 2587 | WF_109_15 | /vgr/pick_up_and_transport | vgr_1 | 418 | WF_109 |
| 2604 | WF_103_30 | /vgr/pick_up_and_transport | vgr_1 | 418 | WF_103 |
| 2645 | WF_108_18 | /hbw/unload | hbw_2 | 401 | WF_108 |

### 3.4 Retry Analysis

Every failed attempt was followed by a successful retry (new `event_id`). Additionally, retries occur even without failures — transport activities frequently repeat multiple times per case:

| Case | Activity | Total Attempts | Failures |
|------|----------|---------------|----------|
| WF_101_30 | /vgr/pick_up_and_transport | 5 | 0 |
| WF_101_31 | /vgr/pick_up_and_transport | 3 | 0 |
| WF_102_31 | /vgr/pick_up_and_transport | 4 | 0 |
| WF_102_32 | /vgr/pick_up_and_transport | 2 | 0 |
| WF_103_29 | /vgr/pick_up_and_transport | 4 | 1 |
| WF_103_30 | /vgr/pick_up_and_transport | 4 | 1 |
| WF_104_20 | /vgr/pick_up_and_transport | 5 | 1 |
| WF_104_20 | /wt/pick_up_and_transport | 2 | 0 |
| WF_105_21 | /vgr/pick_up_and_transport | 4 | 0 |
| WF_105_22 | /vgr/pick_up_and_transport | 3 | 0 |
| WF_108_17 | /vgr/pick_up_and_transport | 4 | 0 |
| WF_109_15 | /vgr/pick_up_and_transport | 4 | 1 |
| WF_1106_21 | /vgr/pick_up_and_transport | 3 | 1 |
| WF_1106_22 | /hbw/get_empty_bucket | 2 | 0 |
| WF_1106_22 | /vgr/pick_up_and_transport | 4 | 0 |
| WF_1107_16 | /vgr/pick_up_and_transport | 4 | 0 |

**16 case+activity combinations** had multiple attempts. The `/vgr/pick_up_and_transport` activity is the most retried, with up to 5 attempts per case.

### 3.5 Failure Rate Modelling Recommendation

- **3 activities with observed failures**: `/hbw/store_empty_bucket` (13.3%), `/vgr/pick_up_and_transport` (9.1%), `/hbw/unload` (5.9%)
- **17 activities with no observed failures**: Flag as "no observed failures" rather than "zero failure rate" — sample sizes are too small to conclude zero risk
- **Unified retry mechanism**: Treat HTTP 418 and 401 as a single failure type. Model as a Bernoulli trial per attempt with activity-specific failure probability
- **Sparse data caveat**: With only 8 failures across 192 attempts, per-activity rates have wide confidence intervals. Consider pooling failure data across all activities for a global failure rate estimate (4.2%) if per-activity granularity is not required

---

## 4. Flags for Modelling Stage

1. **Quantity is deterministic**: No stochastic quantity distribution needed. Use variant-specific constants for the 5 activities with explicit quantities; use 1 for all others.
2. **Failures concentrated in 3 activities**: 87.5% of failures (7/8) occurred in `/vgr/pick_up_and_transport` and `/hbw/store_empty_bucket`. The single `/hbw/unload` failure (HTTP 401) may be an outlier.
3. **Transport retries are structural**: Multiple `/vgr/pick_up_and_transport` attempts per case are normal (not just failure-driven). This reflects the multi-step nature of transport operations in the physical lab.
4. **Sparse failure data**: Per-activity failure rates should be treated as lower bounds. The distribution-fitting agent should consider using a global failure rate with activity-specific adjustments rather than independent per-activity rates.
5. **No scrap or rework**: All failures are retryable (eventually succeed). No workpieces are scrapped or sent to rework.
