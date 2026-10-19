# Extraction Plan — Fischertechnik Lab B

## 1. Overview

This plan specifies parameter extractions required to populate the stochastic simulation model for the Fischertechnik Lab B manufacturing system. The observation window spans ~99 minutes (5943.7 s) with 38 cases, 461 activity instances, and 1383 event rows. No cases are complete within the window.

## 2. Sub-Agent Deployment Table

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| **durations-processing-times-agent** | ✅ YES | Extract service times per activity (start/end timestamps available). Also extract failure probabilities per activity (9 failures observed across 461 instances). |
| **inter-arrival-times-agent** | ✅ YES | Extract arrival/release process for 38 cases. Release rule is open (no WIP cap detected); need empirical inter-arrival distribution. |
| **quantities-quality-agent** | ⚠️ LIMITED | No explicit quantity columns (batch sizes, throughput volumes) in the log schema. Quality is binary (success/failure) and will be handled by durations-processing-times-agent as failure probabilities. Deploy only to confirm no additional quality metrics exist. |
| **distribution-fitting-agent** | ✅ YES | Review and finalize all distributions: service times per activity, inter-arrival times, failure probabilities. Small sample sizes require careful distribution selection. |

## 3. Service Time Extraction (durations-processing-times-agent)

### 3.1 Grouping Strategy

Service times will be extracted **per activity × resource** where the topology shows resource-specific behaviour. This is necessary because:

- **Two production lines** exist with different machines:
  - **Line 1** (primary): `ov_1` → `wt_1` → `mm_1` → `sm_1` → `pm_1`
  - **Line 2** (secondary): `ov_2` → `wt_2` → `mm_2` → `sm_2` → `dm_2`
- Activities like `/ov/burn`, `/mm/mill`, `/sm/sort` occur on both lines and may have different durations.
- Shared resources (`vgr_1`, `vgr_2`, `hw_1`, `hbw_1`, `hbw_2`) are used by all variants.

### 3.2 Grouping Rules

| Activity | Grouping | Rationale |
|---|---|---|
| `/hbw/unload`, `/hbw/store`, `/hbw/store_empty_bucket`, `/hbw/get_empty_bucket` | Per resource (`hbw_1` vs `hbw_2`) | Different warehouses; `hbw_2` is retrieval, `hbw_1` is return |
| `/vgr/pick_up_and_transport` | Per resource (`vgr_1` vs `vgr_2`) | Different grippers with different workloads (vgr_1: 255 instances, vgr_2: 126) |
| `/ov/burn`, `/ov/temper` | Per resource (`ov_1` vs `ov_2`) | Line-specific ovens |
| `/wt/pick_up_and_transport` | Per resource (`wt_1` vs `wt_2`) | Line-specific transporters |
| `/mm/mill`, `/mm/deburr`, `/mm/drill`, `/mm/transport_from_to` | Per resource (`mm_1` vs `mm_2`) | Line-specific milling machines |
| `/sm/sort`, `/sm/transport` | Per resource (`sm_1` vs `sm_2`) | Line-specific sorting machines |
| `/pm/punch_recesses`, `/pm/punch_gill`, `/pm/punch_ribbing` | Single resource (`pm_1`) | Only one punching machine |
| `/dm/lower`, `/dm/cylindrical_drill` | Single resource (`dm_2`) | Only one drilling machine |
| `/hw/human_review` | Single resource (`hw_1`) | Only one human workstation |

### 3.3 Cases to Exclude

| Category | Cases | Reason |
|---|---|---|
| **Left-censored** | WF_101_13, WF_102_14, WF_103_14, WF_104_7 | Initial WIP; first activity start times are truncated |
| **Right-censored** | WF_108_9 | Cut by window end; last activity end times may be incomplete |
| **Failed instances** | 9 instances (response codes 418, 401) | Exclude from service time estimation; extract failure probability separately |

### 3.4 Failure Probability Extraction

- Extract failure rate per activity (9 failures / 461 instances ≈ 1.95% overall)
- Failure types: 418 (precondition not met), 401 (not authorised)
- Retries appear as new activity instances of the same case
- Report failure counts per activity and per resource

## 4. Arrival Process Extraction (inter-arrival-times-agent)

### 4.1 Scope

- Extract inter-arrival times between case releases (first observed activity per case)
- 38 cases total; 4 are left-censored (initial WIP) and should be excluded from inter-arrival estimation
- Effective sample: 33 cases for inter-arrival time estimation

### 4.2 Considerations

- Release rule is **open** (no WIP cap or completion-triggered release)
- Releases appear bursty; no discernible periodic pattern
- Variant mix probabilities are known from topology (9 variants, shares 5.3%–15.8%)
- Extract variant-specific arrival patterns if sample size permits

## 5. Quantity and Quality Extraction (quantities-quality-agent)

### 5.1 Scope

- **Quantities**: No batch size or throughput volume columns detected in the log schema. Each case = 1 workpiece. Skip quantity extraction unless additional columns are found.
- **Quality**: Binary outcome (success/failure) already handled by durations-processing-times-agent. No additional quality metrics (defect rates, rework loops) detected beyond the 9 failures with retries.

### 5.2 Recommendation

Deploy this agent only to confirm no additional quantity/quality columns exist in the raw data. If none found, mark as not needed.

## 6. Distribution Fitting (distribution-fitting-agent)

### 6.1 Parameters to Fit

| Parameter | Sample Size (approx.) | Notes |
|---|---|---|
| Service times per activity × resource | 10–111 per group | Small samples for rare activities (e.g., `/dm/cylindrical_drill`: 24 instances); may need pooling or default distributions |
| Inter-arrival times | 33 cases | Moderate sample; test exponential, gamma, lognormal |
| Failure probabilities | 9 failures total | Too few for per-activity fitting; report as empirical rates with confidence intervals |
| Waiting times (hbw priority queue) | 312 instances | Optional: fit if needed for validation |

### 6.2 Constraints

- Small sample sizes (many activity × resource groups have <20 observations)
- Right-censored observations may bias service time estimates upward
- Consider pooling across resources for activities with similar mechanics (e.g., `/vgr/pick_up_and_transport` on vgr_1 and vgr_2)
- Use non-parametric empirical distributions where parametric fitting is unreliable

## 7. Execution Order

1. **durations-processing-times-agent** — Extract service times and failure probabilities (foundational for all downstream analysis)
2. **inter-arrival-times-agent** — Extract arrival process (independent of service times)
3. **quantities-quality-agent** — Confirm no additional metrics (quick check)
4. **distribution-fitting-agent** — Review all extracted parameters and finalize distributions

## 8. Risk Assessment

| Risk | Impact | Mitigation |
|---|---|---|
| Small sample sizes per activity × resource group | High — unreliable distribution fits | Pool across resources where justified; use empirical distributions |
| No complete cases | High — routing confidence is LOW | Use longest observed partial sequences; flag low-confidence parameters |
| Right-censored service times | Medium — upward bias in durations | Exclude right-censored case (WF_108_9) from estimation |
| Early exits (33 cases) | Medium — may truncate service time data | Treat as censored observations; use only completed activity instances |
| Bursty arrivals | Medium — hard to fit arrival distribution | Use empirical inter-arrival distribution; consider phase-type fitting |
