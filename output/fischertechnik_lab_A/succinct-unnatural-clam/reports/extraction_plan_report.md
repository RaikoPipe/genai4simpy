# Extraction Plan Report — Fischertechnik Lab A

## 1. Review of Discovery Findings

### Dataset
- **Source:** `work_files/eventlog.parquet` (576 rows, lifecycle layout)
- **Activity instances:** 192 (184 success, 8 failure)
- **Cases:** 18 workpieces across 9 product variants
- **Resources:** 15 machines in 9 resource classes (all capacity 1)
- **Observation window:** ~53 minutes (3183 s)
- **Service time formula:** `operation_end_time` − `time:timestamp` on the 'start' lifecycle row

### Topology (Phase 2)
- 9 variants with distinct routing; 3 complete cases (WF_101, WF_102, WF_1106)
- 12 cases exit early after quality gate (`/hw/human_review`) or mid-process
- 3 cases right-censored by window end: `WF_104_21`, `WF_108_18`, `WF_109_16`
- **hbw** uses activity-priority queue (FIFO rejected at 55.9% agreement)
- **vgr** uses FIFO (100% agreement)
- Bursty arrivals: 7 bursts, mean size 2.57, mean gap 377.5 s
- Intra-case concurrency: `/hbw/store_empty_bucket` || `/ov/burn` and `/hbw/store_empty_bucket` || `/vgr/pick_up_and_transport`

### Spec Status
- `variants`, `control_policies`, `initial_state`, `resources` sections are complete
- `activities` section is pending (to be populated by extraction)

---

## 2. Parameter Extraction Agents Required

| Sub-Agent | Deploy? | Reason |
|-----------|---------|--------|
| **durations-processing-times-agent** | **YES** | Service times are extractable from `operation_end_time` − `time:timestamp` on 'start' rows. 184 successful instances provide sufficient data. |
| **inter-arrival-times-agent** | **YES** | Bursty arrival pattern (7 bursts) requires extraction of inter-arrival times and burst/gap structure. |
| **quantities-quality-agent** | **NO** | No quantity or quality measurement columns exist in the log. Batch sizes are 1 (single workpieces). Quality is binary (success/failure) and already captured in early-exit probabilities and failure rates in the topology report. |
| **distribution-fitting-agent** | **YES** | Required to fit parametric distributions to extracted service times and inter-arrival times. |

---

## 3. Extraction Specifications

### 3.1 durations-processing-times-agent

**What to extract:** Service time (processing duration) for each activity instance.

**Formula:** `service_time = operation_end_time − time:timestamp` (computed on the 'start' lifecycle row).

**Grouping strategy:**

| Grouping Level | Activities | Rationale |
|---------------|-----------|-----------|
| **Activity × Resource** | `/vgr/pick_up_and_transport`, `/ov/burn`, `/mm/mill`, `/mm/deburr`, `/mm/drill`, `/sm/sort`, `/sm/transport`, `/wt/pick_up_and_transport` | These activities are executed by different resources (e.g., vgr_1 vs vgr_2, ov_1 vs ov_2, mm_1 vs mm_2). Shop-floor partitioning means `_1` and `_2` resources may have different processing characteristics. |
| **Activity only** | All other activities (`/hbw/unload`, `/hbw/store`, `/hbw/store_empty_bucket`, `/hbw/get_empty_bucket`, `/ov/temper`, `/hw/human_review`, `/dm/lower`, `/dm/cylindrical_drill`, `/pm/punch_recesses`, `/pm/punch_gill`, `/pm/punch_ribbing`, `/mm/transport_from_to`) | Each of these activities is always executed by a single specific resource, so activity-level grouping is sufficient. |

**Cases to include:**
- All 184 successful activity instances
- Retry instances of failed activities (they appear as separate `identifier:id` entries with `lifecycle:state = 'success'`)

**Cases to exclude:**
- 8 failed activity instances (`lifecycle:state = 'failure'`) — exclude from service time estimation; failures are transient errors, not representative of processing duration
- 3 right-censored cases (`WF_104_21`, `WF_108_18`, `WF_109_16`) — exclude all their activity instances to avoid bias from incomplete observations near the window boundary

**Output:** Per-group statistics (count, mean, std, min, max, percentiles) and raw service time samples for distribution fitting.

### 3.2 inter-arrival-times-agent

**What to extract:** Inter-arrival times between case releases (first activity start times).

**Definition:** A case "arrives" when its first activity instance reaches the 'start' lifecycle transition. The first activity is `/hbw/unload` for most variants, or `/vgr/pick_up_and_transport` for WF_104.

**Extraction method:**
1. Identify the first 'start' event for each case (earliest `time:timestamp` among 'start' rows for that `case`)
2. Sort cases by arrival time
3. Compute inter-arrival times as differences between consecutive arrivals
4. Identify burst boundaries using the gap pattern (gaps > threshold indicate burst boundaries)

**Cases to include:**
- All 18 cases (arrival times are not censored — all first activities are observed within the window)

**Cases to exclude:**
- None for arrival extraction (all 18 cases have observable first activities)

**Burst structure to capture:**
- 7 bursts identified in topology
- Extract: burst sizes, intra-burst spacing, inter-burst gaps
- Model as a compound process: burst arrival (Poisson or empirical) + burst size distribution + intra-burst spacing

**Output:** Inter-arrival time samples, burst segmentation (burst IDs, sizes, gaps), and summary statistics for distribution fitting.

### 3.3 distribution-fitting-agent

**What to fit:** Parametric distributions for each extracted parameter group.

**Service time distributions:**
- Fit one distribution per activity×resource group (for multi-resource activities)
- Fit one distribution per activity (for single-resource activities)
- Candidate distributions: exponential, lognormal, gamma, Weibull
- Use AIC/BIC and Kolmogorov-Smirnov to select best fit
- Flag groups with very low sample counts (<5 observations) as low-confidence

**Inter-arrival time distributions:**
- Fit distributions to: (a) inter-burst gaps, (b) intra-burst spacing, (c) burst sizes
- Candidate distributions: exponential (gaps), uniform/constant (intra-burst spacing), Poisson/negative binomial (burst sizes)

**Output:** Fitted distribution parameters, goodness-of-fit statistics, and confidence ratings per group.

---

## 4. Agent Deployment Recommendation

| # | Agent | Priority | Depends On |
|---|-------|----------|------------|
| 1 | durations-processing-times-agent | High | None (runs on raw event log) |
| 2 | inter-arrival-times-agent | High | None (runs on raw event log) |
| 3 | distribution-fitting-agent | Medium | Agents 1 and 2 (needs extracted samples) |

**Execution order:**
1. Run **durations-processing-times-agent** and **inter-arrival-times-agent** in parallel (independent extractions)
2. Run **distribution-fitting-agent** after both extraction agents complete

**Estimated data volume:**
- Service times: ~176 samples (184 success minus ~8 from 3 right-censored cases)
- Inter-arrival times: 17 intervals (18 cases)
- Burst parameters: 7 bursts, 6 inter-burst gaps

**Risk notes:**
- Some activity×resource groups may have very few observations (≤3), especially for rare variants (WF_104, WF_108, WF_109 with 1 case each). Distribution fitting for these groups will be low confidence.
- Early-exit cases contribute valid service times for the activities they completed; these should be included in estimation.
- The 8 failures are excluded from service time estimation but do not affect arrival time extraction.
