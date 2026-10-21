# Quantities & Quality Report — Fischertechnik Lab A

**Generated:** 2025-07-09
**Data:** `eventlog_cleaned.parquet` (576 rows, 192 activity instances, 18 cases, 9 variants)
**Observation window:** 2021-07-06 15:08:27 → 16:01:51 UTC (~53.4 min)

---

## 1 Quantities

### 1.1 Batch Sizes

No batch processing was observed. Each case represents a **single workpiece** processed individually. Processing quantities are always **1**.

### 1.2 Activity Instances per Case

| Statistic | Value |
|-----------|-------|
| Minimum | 1 |
| Maximum | 16 |
| Mean | 10.7 |
| Std Dev | 5.0 |
| Median | 12.5 |

The variation in instance count per case reflects (a) variant-specific routing complexity (different variants have different numbers of activities) and (b) retries after failures.

### 1.3 Activity Instances per Variant

| Variant | Instances | Cases | Instances/Case |
|---------|-----------|-------|----------------|
| WF_101 | 27 | 2 | 13.5 |
| WF_102 | 23 | 2 | 11.5 |
| WF_103 | 30 | 2 | 15.0 |
| WF_104 | 20 | 2 | 10.0 |
| WF_105 | 22 | 2 | 11.0 |
| WF_108 | 14 | 2 | 7.0 |
| WF_109 | 16 | 2 | 8.0 |
| WF_1106 | 24 | 2 | 12.0 |
| WF_1107 | 16 | 2 | 8.0 |

---

## 2 Quality / Outcomes

### 2.1 Overall Failure Rate

| Outcome | Count | Rate |
|---------|-------|------|
| Success | 184 | 95.8% |
| Failure | 8 | 4.2% |
| **Total** | **192** | **100%** |

### 2.2 Failure Rate per Activity

| Activity | Total | Success | Failure | Failure Rate |
|----------|-------|---------|---------|-------------|
| /vgr/pick_up_and_transport | 55 | 50 | 5 | **9.1%** |
| /hbw/store_empty_bucket | 15 | 13 | 2 | **13.3%** |
| /hbw/unload | 17 | 16 | 1 | **5.9%** |
| /hbw/get_empty_bucket | 11 | 11 | 0 | 0.0% |
| /ov/burn | 13 | 13 | 0 | 0.0% |
| /hw/human_review | 14 | 14 | 0 | 0.0% |
| /wt/pick_up_and_transport | 14 | 14 | 0 | 0.0% |
| /mm/deburr | 9 | 9 | 0 | 0.0% |
| /sm/transport | 9 | 9 | 0 | 0.0% |
| /ov/temper | 5 | 5 | 0 | 0.0% |
| /mm/mill | 6 | 6 | 0 | 0.0% |
| /sm/sort | 6 | 6 | 0 | 0.0% |
| /hbw/store | 3 | 3 | 0 | 0.0% |
| /pm/punch_ribbing | 2 | 2 | 0 | 0.0% |
| /dm/cylindrical_drill | 2 | 2 | 0 | 0.0% |
| /dm/lower | 2 | 2 | 0 | 0.0% |
| /mm/transport_from_to | 2 | 2 | 0 | 0.0% |
| /pm/punch_recesses | 2 | 2 | 0 | 0.0% |
| /mm/drill | 4 | 4 | 0 | 0.0% |
| /pm/punch_gill | 1 | 1 | 0 | 0.0% |

**Key finding:** All 8 failures are concentrated in 3 activities:
- `/vgr/pick_up_and_transport` (5 failures, 9.1%) — the most failure-prone activity
- `/hbw/store_empty_bucket` (2 failures, 13.3%) — highest per-instance failure rate
- `/hbw/unload` (1 failure, 5.9%) — the entry-point activity

### 2.3 Failure Rate per Variant

| Variant | Total | Success | Failure | Failure Rate |
|---------|-------|---------|---------|-------------|
| WF_103 | 30 | 27 | 3 | **10.0%** |
| WF_108 | 14 | 13 | 1 | **7.1%** |
| WF_109 | 16 | 15 | 1 | **6.3%** |
| WF_104 | 20 | 19 | 1 | **5.0%** |
| WF_105 | 22 | 21 | 1 | **4.5%** |
| WF_1106 | 24 | 23 | 1 | **4.2%** |
| WF_101 | 27 | 27 | 0 | 0.0% |
| WF_102 | 23 | 23 | 0 | 0.0% |
| WF_1107 | 16 | 16 | 0 | 0.0% |

**Key finding:** Variants WF_101, WF_102, and WF_1107 had zero failures. WF_103 had the highest failure rate (10.0%) with 3 failures across 2 cases.

### 2.4 Failure Rate per Resource

| Resource | Total | Success | Failure | Failure Rate |
|----------|-------|---------|---------|-------------|
| vgr_1 | 37 | 32 | 5 | **13.5%** |
| hbw_2 | 32 | 29 | 3 | **9.4%** |
| hbw_1 | 14 | 14 | 0 | 0.0% |
| vgr_2 | 18 | 18 | 0 | 0.0% |
| hw_1 | 14 | 14 | 0 | 0.0% |
| mm_1 | 14 | 14 | 0 | 0.0% |
| wt_1 | 8 | 8 | 0 | 0.0% |
| ov_1 | 13 | 13 | 0 | 0.0% |
| sm_1 | 9 | 9 | 0 | 0.0% |
| mm_2 | 7 | 7 | 0 | 0.0% |
| wt_2 | 6 | 6 | 0 | 0.0% |
| ov_2 | 5 | 5 | 0 | 0.0% |
| pm_1 | 5 | 5 | 0 | 0.0% |
| sm_2 | 6 | 6 | 0 | 0.0% |
| dm_2 | 4 | 4 | 0 | 0.0% |

**Key finding:** All failures occurred on only 2 resources: `vgr_1` (5 failures) and `hbw_2` (3 failures). No failures on `vgr_2`, `hbw_1`, or any other resource.

### 2.5 Failure Type Distribution

| Status Code | Meaning | Count | Percentage |
|-------------|---------|-------|------------|
| 418 | Precondition not met | 7 | **87.5%** |
| 401 | Not authorised | 1 | **12.5%** |
| **Total** | | **8** | **100%** |

- **HTTP 418 (precondition not met):** 7 failures. All occurred on `/vgr/pick_up_and_transport` (5) and `/hbw/store_empty_bucket` (2). These represent operational preconditions that were not satisfied (e.g., material not in expected position, bucket not empty).
- **HTTP 401 (not authorised):** 1 failure. Occurred on `/hbw/unload` for case `WF_108_18`. This was the only failure on this activity and the only 401 error observed.

### 2.6 Case-Level Failure Analysis

7 out of 18 cases (39%) experienced at least one failure:

| Case | Variant | Failures | Failed Activities |
|------|---------|----------|-------------------|
| WF_103_29 | WF_103 | 2 | /hbw/store_empty_bucket, /vgr/pick_up_and_transport |
| WF_103_30 | WF_103 | 1 | /vgr/pick_up_and_transport |
| WF_104_20 | WF_104 | 1 | /vgr/pick_up_and_transport |
| WF_105_22 | WF_105 | 1 | /hbw/store_empty_bucket |
| WF_108_18 | WF_108 | 1 | /hbw/unload |
| WF_109_15 | WF_109 | 1 | /vgr/pick_up_and_transport |
| WF_1106_21 | WF_1106 | 1 | /vgr/pick_up_and_transport |

Failed operations are modelled as **retries** — a new activity instance of the same type is created for the same case. The failed instance is recorded with `lifecycle:state = "failure"` and the retry instance is recorded separately with its own `identifier:id`.

---

## 3 Simulation Modelling Implications

1. **Failure rate for simulation:** Use an overall failure probability of **p = 0.042** (4.2%) per activity instance. For more granular modelling, apply activity-specific rates (9.1% for `/vgr/pick_up_and_transport`, 13.3% for `/hbw/store_empty_bucket`, 5.9% for `/hbw/unload`, 0% for all others).

2. **Retry behaviour:** Failed activities are automatically retried as new instances. The simulation should model this as a loop: on failure, re-queue the same activity for the same case.

3. **Failure types:** 87.5% of failures are precondition errors (418), suggesting environmental/timing issues rather than access control problems. The single 401 error may represent an anomalous event.

4. **Resource-specific failures:** All failures on `vgr_1` (not `vgr_2`) and `hbw_2` (not `hbw_1`) suggest resource-specific reliability issues. Consider whether resource-specific failure rates are warranted in the simulation.

5. **No batch processing:** Each workpiece is processed individually (batch size = 1). No quantity aggregation is needed.

---

## 4 Limitations

- **Small sample:** Only 8 failures across 192 instances. Per-activity failure rates have high variance (e.g., 2/15 = 13.3% for `/hbw/store_empty_bucket` could easily be 0% or 20% in a different sample).
- **Variant-specific rates:** With only 2 cases per variant, per-variant failure rates are unreliable. The overall 4.2% rate is more robust.
- **No yield/scrap metrics:** The dataset does not contain explicit yield or scrap quantities. All workpieces are processed individually; "quality" is binary (success/failure per activity instance).
