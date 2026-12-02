# Extraction Plan Report — Fischertechnik Lab A

**Generated for:** Phase 4 parameter extraction  
**Data source:** `eventlog_cleaned.parquet` (576 rows, 192 activity instances, 18 cases)  
**Observation window:** 2021-07-06 15:08:27 → 15:61:51 (~53 min)

---

## 1. Sub-Agent Deployment Table

| Sub-Agent | Deploy? | Reason |
|-----------|---------|--------|
| `durations-processing-times-agent` | **Yes** | Start/end timestamps available for all 192 activity instances. Service time = `operation_end_time` − `time:timestamp` (on `start` row). Core parameter for simulation. |
| `inter-arrival-times-agent` | **Yes** | 18 case releases observed with bursty pattern (7 bursts, mean burst size 2.57). Need burst/gap inter-arrival structure, not simple Poisson. |
| `quantities-quality-agent` | **No** | No quantity or quality columns in cleaned data. `response_status_code` (failure classification) was dropped during cleaning. Not needed for core simulation parameters. |
| `distribution-fitting-agent` | **Yes** | Required to fit distributions to extracted service times and inter-arrival times. Small sample sizes per activity will require careful goodness-of-fit assessment. |

---

## 2. Service Time Extraction

### 2.1 Calculation Method

- **Service time** = `operation_end_time` − `time:timestamp` on the `start` row of each activity instance.
- **Excluded:** Failed activity instances (8 of 192, 4.2%). Only `lifecycle:state = 'success'` rows are used. Retries appear as separate activity instances and are included if successful.
- **Right-censored cases excluded:** `WF_104_21`, `WF_108_18`, `WF_109_16` (3 cases). These cases were cut by the observation window end and may have incomplete activity data.

### 2.2 Grouping Strategy

**Default: Group by activity name** (e.g., `/ov/burn`, `/mm/mill`). This is appropriate because:
- Most activities have deterministic resource assignment within each variant (e.g., `/ov/temper` always on `ov_1`).
- Activities shared across variants but assigned to different resources (e.g., `/mm/mill` on `mm_1` for WF_101/WF_103/WF_109, on `mm_2` for WF_104/WF_108) use the same machine type and are assumed to have similar service time distributions.

**Exception — Group by activity × resource where resource-specific behaviour is evident:**
- `/vgr/pick_up_and_transport`: Used on both `vgr_1` and `vgr_2` across variants. Transport distances may differ by shop floor. **Split by resource** (`vgr_1` vs `vgr_2`).
- `/ov/burn`: Used on both `ov_1` and `ov_2`. **Split by resource** to check for floor-specific differences.
- `/mm/mill`, `/mm/deburr`, `/mm/drill`: Used on both `mm_1` and `mm_2`. **Split by resource** as milling parameters may differ.
- `/sm/sort`, `/sm/transport`: Used on both `sm_1` and `sm_2`. **Split by resource**.
- `/wt/pick_up_and_transport`: Used on both `wt_1` and `wt_2`. **Split by resource**.

**Do NOT split (single resource or single-class):**
- `/hbw/unload` (always `hbw_2`), `/hbw/store` (always `hbw_1`), `/hbw/store_empty_bucket` (always `hbw_2`), `/hbw/get_empty_bucket` (always `hbw_1`)
- `/ov/temper` (always `ov_1`)
- `/pm/punch_*` (always `pm_1`)
- `/dm/lower`, `/dm/cylindrical_drill` (always `dm_2`)
- `/hw/human_review` (always `hw_1`)

### 2.3 Expected Sample Sizes

With only 18 cases and 192 total instances, per-activity samples are small (typically 2–6 observations per activity per resource). The distribution-fitting agent must handle low-sample regimes and may need to pool across resources when samples are too thin.

---

## 3. Arrival Process Extraction

### 3.1 Method

- Extract case release times from the first `scheduled` event of each case.
- Compute inter-arrival times between consecutive releases.
- Identify burst structure: group releases separated by < threshold (e.g., 10 s) into bursts; compute intra-burst and inter-burst inter-arrival times.

### 3.2 Cases Included

All 18 cases are included for arrival analysis (including right-censored cases, since their release times are fully observed).

### 3.3 Expected Output

- **Burst inter-arrival times:** Times between burst starts (7 bursts observed).
- **Intra-burst inter-arrival times:** Times between releases within a burst.
- **Burst sizes:** Number of cases per burst (observed range: 1–8).
- Distribution fits for each component (e.g., exponential for gaps, geometric for burst sizes).

---

## 4. Cases and Activities to Exclude

| Category | Cases/Activities | Reason |
|----------|------------------|--------|
| Right-censored cases | `WF_104_21`, `WF_108_18`, `WF_109_16` | Cut by observation window; may have incomplete service times |
| Failed activity instances | 8 instances (4.2%) | `lifecycle:state = 'failure'`; service time may be truncated or anomalous |
| Early-exit cases | 12 cases (e.g., `WF_103_*`, `WF_105_*`) | **NOT excluded** — these are valid process outcomes (quality gate rejection). Their completed activities have valid service times. |

---

## 5. What to Skip and Why

| Item | Skip? | Reason |
|------|-------|--------|
| `planned_operation_time` | Yes | Nominal duration, not observed. Useful for validation but not for parameter extraction. |
| `complete_service_time` | Yes | Includes queueing delay; we need pure service time only. |
| `response_status_code` | Yes | Dropped during cleaning; failure classification not needed for core parameters. |
| `human_workstation_green_button_pressed` | Yes | Very sparse, not simulation-relevant. |
| Waiting time extraction | Yes | Waiting times are extraneous (64% of hbw wait is resource idle). Queueing emerges from resource contention in simulation; no need to parameterize waits separately. |
| Failure/retry modelling | Yes (for now) | 8 failures (4.2%) with retries. Low frequency; can be added in a later phase if needed. |

---

## 6. Data Quality Notes for Downstream Agents

1. **Small samples:** Most activity×resource groups have 2–6 observations. The distribution-fitting agent should use non-parametric or flexible parametric approaches (e.g., empirical CDF, kernel density) and report confidence intervals.
2. **Bursty arrivals:** A simple Poisson process will not reproduce observed WIP dynamics. The inter-arrival agent must model burst/gap structure explicitly.
3. **Resource sharing:** Activities like `/vgr/pick_up_and_transport` are used frequently across variants and both shop floors. Pooling by resource (not by variant) is the right granularity.
4. **Early exits:** 67% of cases terminate before `/hbw/store`. This is a process feature (quality gate rejection), not data loss. Service times for completed activities in early-exit cases are valid.
