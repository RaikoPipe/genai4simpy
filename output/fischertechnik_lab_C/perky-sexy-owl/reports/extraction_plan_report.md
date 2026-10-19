# Extraction Plan Report — Fischertechnik Lab Manufacturing Simulation

## 1. Overview

This plan specifies which statistical parameters must be extracted from the event log to populate the simulation model. The log contains 379 activity instances across 37 workpiece cases, 21 activity types, and 15 resources over ~91 minutes.

---

## 2. Parameter Extractions Required

### 2.1 Service Times (Durations) — REQUIRED

**What:** Extract service times (start → complete) for each activity instance.

**Why:** Service times are the core stochastic parameter for all 21 activity types. The lifecycle layout provides `start` and `complete` timestamps for every instance.

**Grouping strategy:**
- **Primary grouping:** Per activity type (e.g., `/ov/burn`, `/mm/mill`, `/vgr/pick_up_and_transport`).
- **Resource-specific sub-grouping** for activities executed on multiple resources:
  - `/vgr/pick_up_and_transport`: runs on both `vgr_1` and `vgr_2` — extract separately by resource because transport distances differ between shop floors (_1 vs _2).
  - `/mm/deburr`: runs on both `mm_1` and `mm_2` — extract separately by resource.
  - `/sm/sort` and `/sm/transport`: run on both `sm_1` and `sm_2` — extract separately by resource.
  - `/wt/pick_up_and_transport`: runs on both `wt_1` and `wt_2` — extract separately by resource.
  - `/ov/burn`: runs on both `ov_1` and `ov_2` — extract separately by resource.
- All other activities use a single dedicated resource and are grouped by activity type only.

**Cases to include:** All 379 activity instances (including the 5 failures). Failed instances are retried as new instances; their service times are valid observations of the underlying process (the failure is absorbed into the distribution).

**Cases to exclude:** None for service times. Early-exit cases contribute valid service times for the activities they did complete.

**Sample sizes:** Vary by activity. High-frequency activities (`/vgr/pick_up_and_transport` ~100 instances, `/hbw/store_empty_bucket` ~37) have good samples. Low-frequency activities (`/pm/punch_recesses`, `/pm/punch_gill`, `/pm/punch_ribbing`, `/dm/lower`, `/dm/cylindrical_drill`) may have <10 observations each.

### 2.2 Failure Probabilities — REQUIRED (lightweight)

**What:** Extract failure rates per activity type.

**Why:** 5 of 379 instances (1.3%) failed with HTTP 418 or 401. While failures are absorbed into service time distributions (per topology decision), documenting per-activity failure rates is useful for validation and potential explicit failure modeling.

**Grouping:** Per activity type. With only 5 failures total, this is a descriptive extraction, not a distribution-fitting task.

**Method:** Count failures vs total attempts per activity type. Report as proportions with binomial confidence intervals.

### 2.3 Inter-Arrival Times — REQUIRED

**What:** Extract inter-arrival times between case releases (first activity `/hbw/unload` timestamps).

**Why:** The arrival process is bursty: 12 bursts of ~3 cases (~2s within bursts) separated by ~419s gaps. Two distributions are needed:
1. **Burst inter-arrival times:** Time between consecutive releases within a burst (expected: very short, ~2s).
2. **Gap inter-arrival times:** Time between the last release of one burst and the first release of the next burst (expected: ~419s).

**Grouping:** Single stream (all variants mixed). Variant mix is handled by the variant probabilities already in the spec.

**Cases to include:** All 37 case releases.

**Burst detection:** Use the topology report's identification of 12 bursts. A release is within a burst if its IAT to the previous release is below a threshold (e.g., <30s). This separates burst IATs from gap IATs.

### 2.4 Quantity and Quality Statistics — SKIP

**Reason:** No quantity columns exist (each case = 1 workpiece). No quality metrics beyond binary success/failure, which is already captured in failure probabilities. The `human_workstation_green_button_pressed` column is 95% missing and not actionable.

---

## 3. Distribution Fitting — REQUIRED

**What:** Fit probability distributions to extracted service times and inter-arrival times.

**Scope:**
- **Service times:** Fit one distribution per activity type (or per activity × resource where specified above). Expected ~25–30 distributions total.
- **Burst IATs:** Fit one distribution (~15–20 observations).
- **Gap IATs:** Fit one distribution (~11 observations).

**Method:** Compare candidate distributions (exponential, lognormal, gamma, Weibull, normal) using AIC/BIC and goodness-of-fit tests (Kolmogorov-Smirnov, Anderson-Darling). For very small samples (<10), report descriptive statistics and recommend a parametric form based on domain knowledge (e.g., exponential for simple transport, lognormal for machining).

**Low-sample activities:** For activities with <10 observations, consider pooling with similar activities (e.g., all `/pm/*` activities, all `/dm/*` activities) if distributions are statistically indistinguishable. Otherwise, use the sample mean with a high-variance distribution.

---

## 4. Sub-Agent Deployment Table

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| `durations-processing-times-agent` | ✅ Yes | Extract service times for all 21 activity types, with resource-specific splits for 5 multi-resource activities. ~379 observations total. |
| `inter-arrival-times-agent` | ✅ Yes | Extract burst and gap inter-arrival times from 37 case releases. Burst detection required. |
| `quantities-quality-agent` | ❌ No | No quantity or quality columns beyond binary success/failure. Not applicable. |
| `distribution-fitting-agent` | ✅ Yes | Fit distributions to all extracted service times (~25–30 groups) and two IAT streams (burst, gap). |

**Execution order:**
1. `durations-processing-times-agent` — produces service time data
2. `inter-arrival-times-agent` — produces IAT data (independent of #1)
3. `distribution-fitting-agent` — consumes outputs from #1 and #2

Steps 1 and 2 can run in parallel. Step 3 depends on both.

---

## 5. Edge Cases and Decisions

### 5.1 Failed Activity Instances
- **Decision:** Include in service time extraction. The 5 failed instances have valid start→complete durations representing the time the resource was occupied. Failures are followed by retries (new instances), so the total processing time for a workpiece includes both the failed attempt and the retry.
- **Rationale:** In simulation, modeling failures as part of the service time distribution is simpler than explicit failure/retry logic, and matches the topology report's recommendation.

### 5.2 Early-Exit Cases
- **Decision:** Include all completed activities from early-exit cases in service time extraction.
- **Rationale:** These activities ran to completion and have valid service times. The early exit is a routing/variant decision, not a data quality issue.

### 5.3 WF_104 (No Complete Cases)
- **Decision:** Include all 3 partial WF_104 cases in service time extraction for the activities they executed.
- **Rationale:** The activities that did run have valid durations. WF_104's routing is already documented from the longest partial sequence.

### 5.4 Intra-Case Concurrency
- **Decision:** No special handling for concurrent pairs in service time extraction. Service times are measured per activity instance regardless of concurrency.
- **Rationale:** Concurrency affects scheduling logic (already in `control_policies`), not the duration of individual activities.

### 5.5 Low-Sample Activities
- **Decision:** Extract whatever observations exist. Flag activities with <5 observations for manual review during distribution fitting.
- **At-risk activities:** `/pm/punch_recesses` (likely ~2), `/pm/punch_gill` (~3), `/pm/punch_ribbing` (~2), `/dm/lower` (~2), `/dm/cylindrical_drill` (~1), `/ov/temper` (~4).

---

## 6. Expected Outputs

| Output | Format | Consumer |
|---|---|---|
| Service times per activity (× resource) | CSV: activity, resource, duration_s, n_observations | distribution-fitting-agent |
| Failure counts per activity | CSV: activity, failures, total, failure_rate | simulation_spec.json (assumptions) |
| Burst IATs | CSV: burst_id, iat_s | distribution-fitting-agent |
| Gap IATs | CSV: gap_id, iat_s | distribution-fitting-agent |
| Fitted distributions | JSON: activity, distribution_type, parameters, goodness_of_fit | simulation model |

---

## 7. Summary

| Extraction | Status | Observations | Groups |
|---|---|---|---|
| Service times | Required | 379 | ~25–30 (activity × resource) |
| Failure probabilities | Required (descriptive) | 5 failures / 379 total | 21 activity types |
| Inter-arrival times | Required | 37 releases → 36 IATs | 2 (burst, gap) |
| Quantity/quality | Skipped | N/A | N/A |
| Distribution fitting | Required | All above | ~27–32 distributions |
