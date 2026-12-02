# Extraction Plan — Fischertechnik Lab C

## 1. Deployment Table

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| `durations-processing-times-agent` | ✅ YES | Service times available via `operation_end_time` − `time:timestamp` (on 'start' row). 374 successful instances across 21 activities. |
| `inter-arrival-times-agent` | ✅ YES | Bursty open arrival process: 12 bursts, mean size 3.1, gap IAT ~419s, burst IAT ~2s. Requires extraction of burst-level and gap-level inter-arrival times. |
| `quantities-quality-agent` | ❌ NO | No quantity or quality columns in cleaned data. No batch sizes, defect rates (beyond lifecycle outcomes), or quality metrics to extract. |
| `distribution-fitting-agent` | ✅ YES | Required for all extracted parameters: service times per activity, inter-arrival times (burst and gap), and failure probabilities. |

**Execution order:** `durations-processing-times-agent` → `inter-arrival-times-agent` → `distribution-fitting-agent`

---

## 2. durations-processing-times-agent

### 2.1 What to Extract

**Service times** (per activity):
- Computed as `operation_end_time` − `time:timestamp` on the `start` lifecycle row.
- Group by `concept:name` (activity).
- Exclude the 5 failed instances (`lifecycle:state` = `failure`) from service time estimation.
- Include all 374 successful instances.

**Failure probabilities** (per activity):
- Computed as `count(failure) / count(complete)` per activity.
- 5 failures total across 379 instances (1.3% overall).
- Failure detail available via `response_status_code` (418 = precondition, 401 = unauthorized).

### 2.2 Grouping Strategy

**Primary: per activity** — Group service times by `concept:name` (21 distinct activities).

**Secondary: per activity × resource** — Only where the topology shows resource-specific behavior:
- `/vgr/pick_up_and_transport`: Uses `vgr_2` for forward-path (entry) and `vgr_1` for return-path (exit). These may have different service time distributions. Extract separately for `vgr_1` and `vgr_2`.
- `/hbw/unload` and `/hbw/store_empty_bucket`: Always on `hbw_2`.
- `/hbw/get_empty_bucket` and `/hbw/store`: Always on `hbw_1`.
- All other activities use a single resource instance consistently, so per-activity grouping suffices.

**Rationale for resource-specific grouping on VGR:** The topology report shows `vgr_2` handles initial transport (forward path) and `vgr_1` handles return transport. These may involve different travel distances and thus different service times.

### 2.3 Cases to Exclude

- **5 failed instances** (1.3%): Exclude from service time estimation. These are HTTP failures (418, 401) and may have incomplete or anomalous service times.
- **No right-censored cases**: All started activities have complete start→complete pairs.
- **Early exit cases**: Include service times for activities that completed before the early exit. Only exclude the activity at which the case exited (if it didn't complete).

### 2.4 Spec Sections Written/Updated

- `variants[].steps[].service_time`: Distribution parameters (mean, std, or fitted distribution) per activity.
- `variants[].steps[].failure_probability`: Per-activity failure rate.
- `resources[].service_time`: If resource-specific grouping is used, per-resource service time parameters.

### 2.5 Special Considerations

1. **Small sample sizes:** Many activities have only 3–10 observations per variant. Some activities (e.g., `/pm/punch_recesses`, `/pm/punch_ribbing`, `/pm/punch_gill`) may have as few as 2–3 observations total. Distribution fitting will be unreliable for these; consider pooling across variants for common activities or using the planned duration (`planned_operation_time`) as a prior.
2. **`planned_operation_time` column:** Available as a reference duration. Use as a sanity check against observed service times, and as a fallback for activities with very few observations.
3. **Concurrent activities:** Service times for concurrent pairs (e.g., `/hbw/store_empty_bucket` || `/ov/burn`) are independent and should be extracted separately.
4. **Transport activities:** `/vgr/pick_up_and_transport` and `/wt/pick_up_and_transport` may have variable durations depending on source/destination. Consider whether position data in the excluded `parameters` column could help stratify these (likely not worth the effort given small samples).

---

## 3. inter-arrival-times-agent

### 3.1 What to Extract

**Burst-level inter-arrival times:**
- Time between consecutive case arrivals *within* a burst.
- Mean burst IAT: ~1.97s (from topology report).
- Extract all within-burst IATs for distribution fitting.

**Gap-level inter-arrival times:**
- Time between the last case of one burst and the first case of the next burst.
- Mean gap IAT: ~418.8s (from topology report).
- Extract all gap IATs for distribution fitting.

**Burst sizes:**
- Number of cases per burst.
- Mean burst size: 3.1 (from topology report).
- Extract burst size distribution (discrete).

**Variant mix at arrival:**
- Which variant each arriving case belongs to.
- Used to model variant-specific arrival probabilities.

### 3.2 Computation Method

1. Identify case arrival times: The `time:timestamp` of the `scheduled` lifecycle event for the first activity (`/hbw/unload`) of each case.
2. Sort cases by arrival time.
3. Compute inter-arrival times between consecutive cases.
4. Cluster IATs into bursts (IAT < threshold, e.g., 30s) and gaps (IAT > threshold).
5. Extract within-burst IATs, gap IATs, and burst sizes.

### 3.3 Spec Sections Written/Updated

- `arrival_process`: Burst model parameters (burst size distribution, within-burst IAT distribution, gap IAT distribution).
- `variants[].probability`: Variant mix probabilities (already in spec, may be refined).

### 3.4 Special Considerations

1. **Only 12 bursts observed:** Very small sample for gap IAT distribution. May need to assume exponential or use a simple constant with noise.
2. **Within-burst IATs:** ~30 observations (12 bursts × ~2.5 within-burst IATs each). Small but more manageable.
3. **Burst sizes:** 12 observations. Likely follows a Poisson or geometric distribution with λ ≈ 3.1.
4. **Completion-triggered arrivals:** 10.8% of releases occur within 5s of a completion (3.3× over chance). This is a minor effect; model as open bursty arrivals for simplicity.

---

## 4. distribution-fitting-agent

### 4.1 What to Fit

| Parameter | Data Source | Sample Size (approx.) | Notes |
|---|---|---|---|
| Service times per activity | `durations-processing-times-agent` output | 3–50 per activity | Small samples; use non-parametric or simple parametric (exponential, lognormal, gamma) |
| VGR service times (vgr_1 vs vgr_2) | `durations-processing-times-agent` output | ~20–40 per resource | May differ by direction |
| Failure probability per activity | `durations-processing-times-agent` output | 1–5 failures total | Too few for per-activity fitting; use overall 1.3% or pool |
| Within-burst IAT | `inter-arrival-times-agent` output | ~30 | Fit exponential or uniform |
| Gap IAT | `inter-arrival-times-agent` output | 11 | Fit exponential; very small sample |
| Burst size | `inter-arrival-times-agent` output | 12 | Fit Poisson(λ=3.1) or geometric |

### 4.2 Fitting Strategy

1. **Service times:** For each activity, try fitting exponential, lognormal, and gamma distributions. Select based on AIC/BIC. For activities with <5 observations, use the `planned_operation_time` as the mean and assume a coefficient of variation (CV) of 0.2–0.3 based on activities with sufficient data.
2. **Inter-arrival times:** Fit exponential to within-burst IATs and gap IATs separately. For burst sizes, fit Poisson or geometric.
3. **Failure probabilities:** With only 5 failures total, do not fit per-activity distributions. Use the overall failure rate of 1.3% as a constant, or model as a Bernoulli trial with p = 0.013.

### 4.3 Spec Sections Written/Updated

- `variants[].steps[].service_time`: Fitted distribution type and parameters (e.g., `{"type": "exponential", "rate": 0.02}` or `{"type": "lognormal", "mu": 2.5, "sigma": 0.3}`).
- `arrival_process`: Fitted distributions for burst model components.
- `variants[].steps[].failure_probability`: Constant or fitted failure rate.

### 4.4 Special Considerations

1. **Small sample sizes dominate:** Most activities have fewer than 10 observations. Distribution fitting will have high uncertainty. Document confidence intervals or use Bayesian approaches with informative priors from `planned_operation_time`.
2. **WF_104 has no complete cases:** Service times for WF_104-specific activities may only come from incomplete cases. Use cautiously.
3. **Pooling across variants:** For common activities (e.g., `/hbw/unload`, `/vgr/pick_up_and_transport`, `/hbw/store`), pool observations across all variants to improve fitting reliability.
4. **Resource-specific service times:** Only fit separate distributions for `vgr_1` vs `vgr_2` if the data supports it (sufficient observations per resource).

---

## 5. Summary of Data Dependencies

```
eventlog_cleaned.parquet
    │
    ├─► durations-processing-times-agent
    │       ├─ Input: start timestamps, operation_end_time, lifecycle:state, concept:name, org:resource
    │       └─ Output: service times per activity (and per activity×resource for VGR), failure counts
    │
    ├─► inter-arrival-times-agent
    │       ├─ Input: scheduled timestamps for /hbw/unload, case IDs, process_model_id
    │       └─ Output: within-burst IATs, gap IATs, burst sizes, variant mix
    │
    └─► distribution-fitting-agent
            ├─ Input: service times from durations agent, IATs from arrival agent
            └─ Output: fitted distribution parameters for simulation_spec.json
```

---

## 6. Assumptions Documented

1. **Service time definition:** `operation_end_time` − `time:timestamp` on the `start` row. This excludes queueing/waiting time.
2. **Failed instances excluded from service times:** 5 failures (1.3%) are not used for service time estimation.
3. **Early exit cases:** Service times for completed activities within early-exit cases ARE included. Only the incomplete terminal activity is excluded.
4. **VGR resource-specific grouping:** `/vgr/pick_up_and_transport` is split by `vgr_1` vs `vgr_2` due to different transport directions. All other activities use per-activity grouping only.
5. **Failure rate:** Modeled as a constant 1.3% Bernoulli trial rather than per-activity rates, due to insufficient failure observations.
6. **Burst detection threshold:** 30s gap between arrivals defines burst boundaries. This is consistent with the topology report's finding of ~419s mean gap IAT vs ~2s mean burst IAT.
7. **Small sample handling:** For activities with <5 observations, use `planned_operation_time` as the mean and assume CV = 0.25 (based on activities with sufficient data).
8. **No quantities-quality extraction:** The dataset contains no batch quantities, quality grades, or defect metrics beyond the binary success/failure lifecycle state.
