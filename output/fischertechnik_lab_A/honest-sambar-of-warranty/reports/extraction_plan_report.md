# Extraction Plan Report — Fischertechnik Lab A

## 1. Overview

| Attribute | Value |
|-----------|-------|
| Source | `eventlog_cleaned.parquet` (576 rows, 192 activity instances, 18 cases) |
| Observation window | 2021-07-06 15:08:27 → 15:61:51 (~53 min, 3183.2 s) |
| Activities | 20 distinct |
| Resources | 15 concrete (9 resource classes) |
| Variants | 9 (WF_101, WF_102, WF_103, WF_104, WF_105, WF_108, WF_109, WF_1106, WF_1107) |
| Success rate | 184/192 (95.8%); 8 retryable failures (HTTP 418/401) |
| Complete cases | 3/18 |

---

## 2. Agent Deployment Recommendation

| Sub-Agent | Deploy? | Reason |
|-----------|---------|--------|
| **durations-processing-times-agent** | **Yes** | 192 activity instances with start→complete timestamps. Service times computable for all 20 activities. Pool identical hardware performing the same activity. |
| **inter-arrival-times-agent** | **Yes** | Bursty arrival pattern: 7 bursts (mean size 2.57), gap IAT mean 377.5 s. First burst of 8 cases is part of observed data, not extra. Model burst sizes and gap inter-arrivals. |
| **quantities-quality-agent** | **Yes** | `quantity` column parsed from parameters (extract per-activity). Failure data available via `response_status_code` (418/401) — model per-activity failure rates as unified retry mechanism. |
| **distribution-fitting-agent** | **Yes** | Required for service times (per activity), gap inter-arrivals, burst sizes, and failure rates. Sparse data for some activities requires careful distribution selection. |

---

## 3. Service Time Extraction

### 3.1 Grouping Strategy

**Rule:** Group by activity. Pool across identical hardware performing the same activity. Never pool across different activities.

### 3.2 Activity Grouping Table

| Activity | Resources Used | Pooling | Observations (est.) | Notes |
|----------|---------------|---------|---------------------|-------|
| `/hbw/unload` | hbw_2 only | Single resource | ~18 | All variants start here |
| `/hbw/store_empty_bucket` | hbw_2 only | Single resource | ~14 | Not in WF_102, WF_1106 |
| `/hbw/get_empty_bucket` | hbw_1 only | Single resource | ~15 | Return sequence |
| `/hbw/store` | hbw_1 only | Single resource | ~3 | Terminal; very sparse |
| `/vgr/pick_up_and_transport` (first) | vgr_2 only | Single resource | ~18 | First transport from hbw_2 |
| `/vgr/pick_up_and_transport` (subsequent) | vgr_1 only | Single resource | ~60+ | All subsequent transports |
| `/ov/burn` | ov_1, ov_2 | **Pool** (identical hardware) | ~15 | Flag for revisit at modeling stage |
| `/ov/temper` | ov_1 only | Single resource | ~6 | WF_101, WF_103, WF_109 only |
| `/mm/mill` | mm_1, mm_2 | **Pool** (identical hardware) | ~8 | Flag for revisit |
| `/mm/drill` | mm_1, mm_2 | **Pool** (identical hardware) | ~6 | Flag for revisit |
| `/mm/deburr` | mm_1, mm_2 | **Pool** (identical hardware) | ~12 | Flag for revisit |
| `/mm/transport_from_to` | mm_2 only | Single resource | ~1 | WF_1106 only; very sparse |
| `/sm/sort` | sm_1, sm_2 | **Pool** (identical hardware) | ~6 | Flag for revisit |
| `/sm/transport` | sm_1, sm_2 | **Pool** (identical hardware) | ~8 | Flag for revisit |
| `/wt/pick_up_and_transport` | wt_1, wt_2 | **Pool** (identical hardware) | ~12 | Flag for revisit |
| `/dm/lower` | dm_2 only | Single resource | ~1 | WF_102 only; very sparse |
| `/dm/cylindrical_drill` | dm_2 only | Single resource | ~1 | WF_1106 only; very sparse |
| `/pm/punch_recesses` | pm_1 only | Single resource | ~1 | WF_103 only; very sparse |
| `/pm/punch_gill` | pm_1 only | Single resource | ~1 | WF_104 only; very sparse |
| `/pm/punch_ribbing` | pm_1 only | Single resource | ~2 | WF_109, WF_1107; very sparse |
| `/hw/human_review` | hw_1 only | Single resource | ~15 | Single resource |

### 3.3 Cases to Exclude from Service Times

- **8 failed attempts** (lifecycle:state = "failure"): Exclude from service time estimation. These are retryable failures (HTTP 418/401) that trigger a new event_id (new attempt). Only successful completions contribute to service time distributions.
- **4 excluded cases** (WF_104_21, WF_108_18, WF_109_16, WF_1107_17): Right-censored at window end. Their terminal activities may have incomplete service times. Exclude from service time estimation.

### 3.4 Sparse Data Handling

Activities with ≤2 observations (`/hbw/store`, `/mm/transport_from_to`, `/dm/lower`, `/dm/cylindrical_drill`, `/pm/punch_recesses`, `/pm/punch_gill`, `/pm/punch_ribbing`):
- Extract whatever observations are available
- Flag as "insufficient data" for distribution fitting
- Recommend using planned durations (`planned_operation_time`) as fallback at modeling stage

### 3.5 burn_workpiece_size Context

- At `/ov/burn`: `burn_workpiece_size` is **categorical and deterministic per variant** — do not model as random variable
- At drill steps (`/mm/drill`, `/dm/cylindrical_drill`): `burn_workpiece_size` is **numeric** — may influence processing time; flag for conditional analysis

---

## 4. Arrival Process Extraction

### 4.1 Model Structure

Model arrivals as **bursts of near-simultaneous releases** separated by longer gaps:

1. **Gap process**: Inter-arrival times between bursts (mean ~377.5 s)
2. **Burst size distribution**: Number of cases per burst (mean ~2.57, range 1–8)
3. **Intra-burst IAT**: Near-simultaneous releases within a burst (mean ~1.6 s)

### 4.2 First Burst

The first 8 cases form one burst at the start of the observation window. This is **part of the observed burst size distribution**, not an extra arrival stream. Include it in burst size estimation.

### 4.3 Cases to Exclude

- **4 excluded cases** (WF_104_21, WF_108_18, WF_109_16, WF_1107_17): Right-censored; their arrival timestamps may be at the window edge. Exclude from arrival estimation to avoid bias.
- Use `scheduled` transition timestamps (enabled time) for arrival times.

### 4.4 Extraction Method

1. Identify all `scheduled` transitions for `/hbw/unload` (first activity for most variants)
2. For WF_104, use first observed activity (`/vgr/pick_up_and_transport`) as arrival proxy
3. Cluster timestamps into bursts using a gap threshold (e.g., >60 s gap = new burst)
4. Extract: burst sizes, gap IATs, intra-burst IATs

---

## 5. Quantities and Quality Extraction

### 5.1 Quantities

- **Source**: `quantity` column (parsed from `parameters`)
- **Strategy**: Extract per-activity quantity distribution
- **Expectation**: Likely constant (quantity = 1 for most operations); verify from data
- **Action**: If constant, record as deterministic. If variable, extract distribution per activity

### 5.2 Quality / Failure Rates

- **Source**: `lifecycle:state` (success/failure) and `response_status_code` (200/401/418)
- **Strategy**: Model per-activity failure rates
- **Unified retry**: Treat 418 (precondition failure) and 401 (auth failure) as a single retry mechanism. A failure triggers a new event_id that repeats the same activity until success.
- **Extraction**: For each activity, compute failure rate = failures / total attempts (including retries)
- **Note**: 8 failures across 192 instances (4.2% overall). Per-activity rates will be sparse; flag activities with 0 failures as "no observed failures" rather than "zero failure rate"

### 5.3 Event Semantics

- **One event_id = one attempt**. The complete row is terminal.
- A retry appears as a **new event_id** repeating the same activity.
- For service time estimation: use only successful attempts
- For failure rate estimation: count all attempts (success + failure)

---

## 6. Distribution Fitting Plan

### 6.1 Service Times (per activity)

| Priority | Activities | Strategy |
|----------|-----------|----------|
| High (≥5 obs) | `/hbw/unload`, `/hbw/store_empty_bucket`, `/vgr/pick_up_and_transport` (both), `/ov/burn`, `/mm/deburr`, `/hw/human_review`, `/hbw/get_empty_bucket`, `/wt/pick_up_and_transport` | Fit candidate distributions (Exponential, Lognormal, Gamma, Weibull); select via AIC/BIC |
| Medium (3–4 obs) | `/ov/temper`, `/sm/sort`, `/sm/transport`, `/mm/mill`, `/mm/drill` | Fit distributions with caution; may default to Exponential if data too sparse |
| Low (≤2 obs) | `/hbw/store`, `/mm/transport_from_to`, `/dm/lower`, `/dm/cylindrical_drill`, `/pm/*`, `/hbw/store` | Flag as insufficient; recommend planned duration fallback |

### 6.2 Arrival Process

| Component | Data | Strategy |
|-----------|------|----------|
| Gap IATs | ~6 gaps between 7 bursts | Fit Exponential or Gamma; small sample |
| Burst sizes | 7 observations | Empirical distribution (too sparse for parametric) |
| Intra-burst IATs | Variable per burst | Fit Exponential; near-simultaneous releases |

### 6.3 Failure Rates

| Component | Data | Strategy |
|-----------|------|----------|
| Per-activity failure rate | 8 failures / 192 attempts | Binomial proportion; flag sparse activities |

---

## 7. Summary of Extraction Tasks

| Task | Agent | Input | Output |
|------|-------|-------|--------|
| Service times per activity | durations-processing-times-agent | start→complete timestamps, 184 successful instances | Per-activity duration samples |
| Arrival process | inter-arrival-times-agent | scheduled timestamps, burst detection | Gap IATs, burst sizes, intra-burst IATs |
| Quantities | quantities-quality-agent | `quantity` column | Per-activity quantity values |
| Failure rates | quantities-quality-agent | lifecycle:state, response_status_code | Per-activity failure rates |
| Distribution fitting | distribution-fitting-agent | All extracted samples | Fitted distributions with parameters |

---

## 8. Flags for Modeling Stage

1. **Pooled identical hardware**: `/ov/burn`, `/mm/mill`, `/mm/drill`, `/mm/deburr`, `/sm/sort`, `/sm/transport`, `/wt/pick_up_and_transport` — single distribution per activity across line 1 and line 2 machines. Revisit if line-specific behavior is needed.
2. **VGR transport split**: First transport (vgr_2) and subsequent transports (vgr_1) modeled separately due to different roles.
3. **Very sparse activities**: 7 activities with ≤2 observations; recommend planned duration fallback.
4. **burn_workpiece_size**: Context-dependent (categorical at `/ov/burn`, numeric at drill steps).
5. **Early exits**: 6/9 variants have early_exit_p = 1.0 (no complete cases); exit points may reflect window truncation.
6. **hbw priority queue**: Non-FIFO; activity priority `/hbw/store` > `/hbw/store_empty_bucket` > `/hbw/get_empty_bucket` > `/hbw/unload`.
