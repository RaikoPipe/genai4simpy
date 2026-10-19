# Extraction Plan Report — Miniature Fluorescent Myna (Fischertechnik Lab C)

## 1. Overview

This plan specifies parameter extraction from the cleaned event log (`eventlog_cleaned.parquet`, 379 activity instances across 37 cases, 21 distinct activities) to populate the SimPy digital twin. The goal is to extract **actual observed behavior** (digital twin of real system), not planned/target values.

---

## 2. Agent Deployment Table

| Sub-Agent | Deploy? | Reason |
|-----------|---------|--------|
| `durations-processing-times-agent` | ✅ Yes | 21 activities with start/end timestamps; extract processing durations per activity |
| `inter-arrival-times-agent` | ✅ Yes | 37 case releases with bursty pattern; extract gap and burst inter-arrival times |
| `quantities-quality-agent` | ❌ No | No quantity or quality columns in the data. Success/failure outcomes are already captured as early exit probabilities in the topology. |
| `distribution-fitting-agent` | ✅ Yes | Required for all extracted durations and inter-arrival times to determine appropriate probability distributions |

---

## 3. durations-processing-times-agent

### 3.1 What to Extract

Extract **processing duration** for each of the 21 distinct activities, computed as:

```
duration = operation_end_time − time:timestamp  (on `start` transition rows only)
```

### 3.2 Grouping Strategy

**Group by activity name** (`concept:name`), not by activity × resource.

**Rationale:** Resources within the same class (e.g., `ov_1` vs `ov_2`) are identical machines on parallel tracks. Processing time is determined by the activity type, not the specific resource instance. The topology confirms deterministic resource assignment per activity per variant, so pooling across resource instances increases sample size without introducing heterogeneity.

### 3.3 Activities to Extract (21 total)

| # | Activity | Track(s) | Expected Samples |
|---|----------|----------|-----------------|
| 1 | `/hbw/unload` | Track 2 (hbw_2) | ~37 |
| 2 | `/hbw/store_empty_bucket` | Track 2 (hbw_2) | ~37 |
| 3 | `/hbw/get_empty_bucket` | Track 1 (hbw_1) | ~15 |
| 4 | `/hbw/store` | Track 1 (hbw_1) | ~13 |
| 5 | `/vgr/pick_up_and_transport` | Both (vgr_1, vgr_2) | ~120+ |
| 6 | `/ov/burn` | Both (ov_1, ov_2) | ~37 |
| 7 | `/ov/temper` | Track 1 (ov_1) | ~11 |
| 8 | `/wt/pick_up_and_transport` | Both (wt_1, wt_2) | ~37 |
| 9 | `/mm/mill` | Both (mm_1, mm_2) | ~12 |
| 10 | `/mm/deburr` | Both (mm_1, mm_2) | ~15 |
| 11 | `/mm/drill` | Track 2 (mm_2) | ~6 |
| 12 | `/mm/transport_from_to` | Both (mm_1, mm_2) | ~7 |
| 13 | `/sm/sort` | Both (sm_1, sm_2) | ~11 |
| 14 | `/sm/transport` | Both (sm_1, sm_2) | ~14 |
| 15 | `/pm/punch_recesses` | Track 1 (pm_1) | ~2 |
| 16 | `/pm/punch_ribbing` | Track 1 (pm_1) | ~2 |
| 17 | `/pm/punch_gill` | Track 1 (pm_1) | ~4 |
| 18 | `/dm/lower` | Track 2 (dm_2) | ~2 |
| 19 | `/dm/drill` | Track 2 (dm_2) | ~3 |
| 20 | `/hw/human_review` | Track 1 (hw_1) | ~15 |
| 21 | `/dm/cylindrical_drill` | Track 2 (dm_2) | ~1 |

### 3.4 Cases to Exclude

| Exclusion | Reason |
|-----------|--------|
| 5 failure activity instances (`lifecycle:state` = `failure`) | Failed completions may have abnormal durations (e.g., aborted early) |
| `/hbw/unload` 0.03s outlier | Known data error; duration is physically implausible |
| WF_104 rework-loop instances | Rework passes through `/ov/burn`, `/wt/pick_up_and_transport`, `/mm/mill`, `/sm/sort` are duplicates of first-pass processing; include them in the same activity pool (they represent the same physical operations) |

### 3.5 Special Considerations

1. **`/ov/burn`**: Use **actual observed mean (~31s)**, NOT the planned duration (222s). The planned time is a target that does not reflect actual oven behavior. The digital twin must replicate observed throughput.

2. **Low-sample activities**: Several activities have very few observations (≤3 instances): `/pm/punch_recesses` (2), `/pm/punch_ribbing` (2), `/dm/lower` (2), `/dm/cylindrical_drill` (1). For these, the distribution-fitting agent should use conservative defaults (e.g., fixed duration = observed mean, or exponential with observed mean) and flag them for review.

3. **`/vgr/pick_up_and_transport`**: This is the most frequent activity (~120+ instances) and appears in all variants. It may have different duration characteristics depending on the distance traveled (Track 1↔Track 2 transfers vs within-track). However, given the data structure does not encode distance, pool all instances together. If the distribution-fitting agent finds bimodality, consider splitting by resource (vgr_1 vs vgr_2) as a proxy for track.

4. **`/hw/human_review`**: Human-dependent activity; expect higher variance than machine activities. May benefit from a distribution with heavier tails (e.g., lognormal or gamma).

---

## 4. inter-arrival-times-agent

### 4.1 What to Extract

Extract the **inter-arrival times between case releases** (first `/hbw/unload` per case), then decompose into two regimes:

1. **Gap inter-arrival times**: Time between bursts (expected ~419s mean)
2. **Burst inter-arrival times**: Time between cases within a burst (expected ~2s mean)

### 4.2 Arrival Process Model

**Single global arrival process** — one order stream enters via `/hbw/unload` at `hbw_2`. The 9 process model variants are interleaved draws from this single stream, selected according to variant probabilities (from the spec).

### 4.3 Extraction Method

1. Identify all 37 case release timestamps (first `start` transition of `/hbw/unload` per case)
2. Sort chronologically and compute successive differences
3. Cluster into bursts: cases arriving within a short window (e.g., <30s) of each other belong to the same burst
4. Extract:
   - **Burst sizes**: Number of cases per burst (12 bursts observed, mean ~3.1)
   - **Within-burst IATs**: Inter-arrival times between consecutive cases in the same burst
   - **Between-burst IATs**: Inter-arrival times between the last case of one burst and the first case of the next burst

### 4.4 Cases to Exclude

None — all 37 releases are valid observations within the 91-minute window. No initial WIP to exclude.

### 4.5 Special Considerations

1. **Burst detection threshold**: Use a gap threshold of ~30s (well below the mean gap IAT of 419s, well above the mean burst IAT of 2s) to separate bursts from gaps.

2. **Small sample**: Only 12 bursts and 37 total releases. Distribution fitting will be constrained. Recommend:
   - **Burst size**: Poisson(λ=3.1) or geometric distribution
   - **Gap IAT**: Exponential(λ=1/419) — standard for open release processes
   - **Burst IAT**: Fixed or uniform around 2s (too few samples for distribution fitting)

3. **Not completion-triggered**: Only 8.1% of releases occur within 5s of a completion (barely above chance). Model as open release, not closed-loop.

---

## 5. distribution-fitting-agent

### 5.1 Scope

Fit probability distributions to:

| Parameter Set | Source Agent | Count |
|---------------|-------------|-------|
| Processing durations | durations-processing-times-agent | 21 activities |
| Gap inter-arrival times | inter-arrival-times-agent | 1 (between-burst) |
| Burst inter-arrival times | inter-arrival-times-agent | 1 (within-burst) |
| Burst sizes | inter-arrival-times-agent | 1 (discrete) |

### 5.2 Candidate Distributions

| Parameter Type | Candidates (in priority order) |
|----------------|--------------------------------|
| Processing durations (machine) | Exponential, Gamma, Lognormal, Normal (truncated) |
| Processing durations (human: `/hw/human_review`) | Lognormal, Gamma, Exponential |
| Processing durations (transport: `/vgr/pick_up_and_transport`) | Exponential, Gamma, Lognormal |
| Gap IAT | Exponential, Gamma |
| Burst IAT | Fixed, Uniform, Exponential |
| Burst size | Poisson, Geometric |

### 5.3 Fitting Method

1. Use maximum likelihood estimation (MLE) for continuous distributions
2. Use Akaike Information Criterion (AIC) or Bayesian Information Criterion (BIC) to select the best-fitting distribution
3. For activities with ≤3 samples, use the observed mean as a fixed duration and flag for manual review
4. Apply goodness-of-fit tests (Kolmogorov-Smirnov or Anderson-Darling) where sample size permits

### 5.4 Special Considerations

1. **`/ov/burn`**: Force the fitted distribution to have a mean close to the observed ~31s. Do not use the planned duration (222s) as a constraint.

2. **Low-sample activities**: For activities with 1–2 observations (`/dm/cylindrical_drill`, `/pm/punch_recesses`, `/pm/punch_ribbing`, `/dm/lower`), the agent should:
   - Report the observed mean and standard deviation (if available)
   - Recommend a fixed duration equal to the observed mean
   - Flag these as "insufficient data for distribution fitting"

3. **Outlier handling**: The agent should detect and report outliers (e.g., using IQR method) before fitting. The known `/hbw/unload` 0.03s outlier should be excluded upstream.

---

## 6. Summary of Extraction Pipeline

```
eventlog_cleaned.parquet
    │
    ├─→ durations-processing-times-agent
    │       ├─ Compute duration from start rows (operation_end_time − timestamp)
    │       ├─ Group by activity name (21 groups)
    │       ├─ Exclude: 5 failures, /hbw/unload 0.03s outlier
    │       └─→ Output: 21 duration samplesets
    │
    ├─→ inter-arrival-times-agent
    │       ├─ Extract release timestamps (first /hbw/unload per case)
    │       ├─ Cluster into bursts (threshold ~30s)
    │       ├─ Extract gap IATs, burst IATs, burst sizes
    │       └─→ Output: 3 sample sets (gap IAT, burst IAT, burst size)
    │
    └─→ distribution-fitting-agent
            ├─ Fit distributions to 21 duration sample sets
            ├─ Fit distributions to 3 arrival sample sets
            ├─ Select best distribution per AIC/BIC
            └─→ Output: Fitted distribution parameters for all 24 parameter sets
```

---

## 7. Assumptions and Decisions

| # | Decision | Rationale |
|---|----------|-----------|
| 1 | Group durations by activity name, not activity × resource | Resources within a class are identical; pooling increases sample size |
| 2 | Exclude 5 failure instances from duration estimation | Failed completions may have abnormal durations |
| 3 | Exclude `/hbw/unload` 0.03s outlier | Known data error |
| 4 | Include WF_104 rework-loop durations in same activity pools | Rework passes are the same physical operations |
| 5 | Use observed mean for `/ov/burn` (~31s), not planned (222s) | Digital twin of actual behavior |
| 6 | Single global arrival process, not per-variant | One order stream, variants are interleaved draws |
| 7 | Two-regime arrival model (gap + burst) | Evidence from topology: 12 bursts, mean size 3.1 |
| 8 | Do NOT deploy quantities-quality-agent | No quantity/quality columns in data |
| 9 | Fixed duration for activities with ≤2 samples | Insufficient data for distribution fitting |
| 10 | Early exits are real scrap, not censored data | 24 cases end mid-process well inside the observation window |
