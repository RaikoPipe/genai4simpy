# Extraction Plan Report — Fischertechnik Lab C

## 1. Scope and Data Availability

| Parameter | Value |
|---|---|
| Source | `eventlog_cleaned.parquet` (1,137 rows, 379 activity instances, 37 cases) |
| Duration source | `operation_end_time` − `time:timestamp` from **`start`** transition rows only |
| Planned duration | `planned_operation_time` (reference only; use observed for digital twin) |
| Waiting time | `start` timestamp − `scheduled` timestamp (100% observed) |
| Failure rate | 5/379 (1.3%) — all have `lifecycle:state = "failure"` |

## 2. Parameter Extractions Required

### 2.1 Service Times Per Activity — **EXTRACT**

**Rationale:** Start and complete timestamps exist for all 379 activity instances. Building a digital twin of actual behavior requires observed durations, not planned targets.

**Grouping strategy:** Per **activity name** (not activity × resource).

- Track-specific activities (`/ov/burn`, `/mm/mill`, `/mm/drill`, etc.) are already unique to a single resource, so grouping by activity is equivalent to grouping by activity × resource.
- Shared-resource activities (`/vgr/pick_up_and_transport`, `/hbw/unload`, `/hbw/store`, etc.) should pool across resource instances (vgr_1/vgr_2, hbw_1/hbw_2) because they belong to a shared resource pool.
- No evidence of resource-specific duration differences within shared pools.

**Activities to extract (21 distinct):**

| Activity | Instances | Track | Notes |
|---|---|---|---|
| `/hbw/unload` | 37 | Shared | Exclude 0.03s outlier (data error) |
| `/hbw/store_empty_bucket` | 34 | Shared | |
| `/hbw/store` | 13 | Shared | |
| `/hbw/get_empty_bucket` | 14 | Shared | |
| `/vgr/pick_up_and_transport` | 104 | Shared | Highest volume; pool vgr_1 + vgr_2 |
| `/ov/burn` | 32 | Both | **Use observed mean (~31s), not planned (222s)** |
| `/ov/temper` | 8 | Track 1 | |
| `/wt/pick_up_and_transport` | 29 | Both | |
| `/mm/mill` | 11 | Track 1 | |
| `/mm/deburr` | 19 | Both | |
| `/mm/drill` | 8 | Track 2 | |
| `/mm/transport_from_to` | 3 | Both | Low count (3) |
| `/sm/sort` | 13 | Both | |
| `/sm/transport` | 19 | Both | |
| `/hw/human_review` | 17 | Shared | |
| `/dm/lower` | 4 | Track 2 | Low count (4) |
| `/dm/drill` | 4 | Track 2 | Low count (4) |
| `/dm/cylindrical_drill` | 2 | Track 2 | Very low count (2) |
| `/pm/punch_gill` | 4 | Shared | Low count (4) |
| `/pm/punch_recesses` | 2 | Shared | Very low count (2) |
| `/pm/punch_ribbing` | 2 | Shared | Very low count (2) |

**Low-count warning:** 6 activities have ≤4 instances. Distribution fitting will be unreliable for these; consider using fixed durations or borrowing strength from similar activities.

### 2.2 Inter-Arrival Times — **EXTRACT**

**Rationale:** Single global arrival process feeding the system. Releases are bursty (12 bursts, ~3 cases/burst, ~2s within burst, ~419s between bursts).

**Extraction method:**
- Compute case-level arrival times from the first activity start (`/hbw/unload` `start` timestamp) per case.
- Sort 37 cases by arrival time and compute 36 inter-arrival times.
- Model as a two-phase process: burst internal IAT (~2s) and burst gap IAT (~419s), or fit a single distribution (e.g., lognormal, gamma) to the marginal IAT distribution.

**Variant mix:** 9 variants arrive as interleaved draws. Variant proportions from observed mix:

| Variant | Cases | Proportion |
|---|---|---|
| WF_1106 | 6 | 16.2% |
| WF_102 | 5 | 13.5% |
| WF_103 | 5 | 13.5% |
| WF_101 | 4 | 10.8% |
| WF_105 | 4 | 10.8% |
| WF_1107 | 4 | 10.8% |
| WF_104 | 3 | 8.1% |
| WF_108 | 3 | 8.1% |
| WF_109 | 3 | 8.1% |

### 2.3 Quantities and Quality — **SKIP**

**Rationale:** No columns in the dataset represent batch quantities, throughput volumes, or quality metrics (defect rates, scrap quantities). The `lifecycle:state` column captures success/failure per activity instance (5 failures, 1.3%), but this is handled as routing/early-exit probability, not as a separate quality parameter.

### 2.4 Distribution Fitting — **EXTRACT**

**Rationale:** Required for all stochastic parameters (service times, inter-arrival times).

**Scope:**
- Fit distributions to service times for each of the 21 activities.
- Fit distribution(s) to inter-arrival times (global process).
- For low-count activities (≤4 instances), report descriptive statistics only and flag for manual review.

**Candidate distributions:** Exponential, lognormal, gamma, Weibull, normal (for activities with low CV). Use AIC/BIC and Kolmogorov-Smirnov for selection.

## 3. Case Handling and Exclusions

| Category | Cases | Action |
|---|---|---|
| Complete cases (13) | WF_101×2, WF_102×2, WF_103×2, WF_105×2, WF_108×1, WF_109×2, WF_1106×1, WF_1107×1 | Use for routing estimation (already in spec) |
| Incomplete cases (24) | Early exits at various points | Use for duration extraction (activity instances are valid) |
| Right-censored | 0 | N/A |
| Left-censored | 0 | N/A |
| `/hbw/unload` 0.03s outlier | 1 instance | **Exclude** from duration extraction (data error) |
| `/ov/burn` planned time | — | **Ignore** planned (222s); use observed (~31s) |
| WF_104 rework | 3 cases, 0 complete | Treat as probabilistic branch after `/hw/human_review` failure |

**Duration extraction uses all 379 activity instances** (minus the 0.03s outlier), including those from incomplete cases. Incomplete cases still have valid start→end durations for the activities they did complete.

## 4. Agent Deployment Recommendation

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| `durations-processing-times-agent` | **YES** | 21 activities with start/end timestamps; extract per-activity service time distributions |
| `inter-arrival-times-agent` | **YES** | Single global arrival process; 37 case arrival times → 36 IATs; bursty pattern |
| `quantities-quality-agent` | **NO** | No quantity or quality columns in dataset; failure rate handled via routing |
| `distribution-fitting-agent` | **YES** | Fit distributions to all extracted service times and IATs |

## 5. Extraction Execution Order

1. **`durations-processing-times-agent`** — Extract service times for all 21 activities, grouped by activity name. Exclude the `/hbw/unload` 0.03s outlier. Flag low-count activities (≤4 instances).
2. **`inter-arrival-times-agent`** — Extract 36 inter-arrival times from case-level first-activity timestamps. Characterize burst structure (burst IAT vs gap IAT).
3. **`distribution-fitting-agent`** — Fit distributions to all extracted parameters. For low-count activities, provide descriptive statistics and recommend fixed-duration fallbacks.

## 6. Special Handling Notes

### 6.1 `/ov/burn` Duration Override
- **Planned duration:** 222s (from `planned_operation_time`)
- **Observed mean:** ~31s (from actual start→end timestamps)
- **Decision:** Use observed ~31s. The planned time is a system configuration target, not actual behavior. Digital twin must reflect observed performance.

### 6.2 `/hbw/unload` Outlier
- One instance has a duration of 0.03s, which is a data error (likely a timestamp recording issue).
- **Decision:** Exclude this single instance from duration statistics. Use remaining 36 instances.

### 6.3 WF_104 Rework Loop
- WF_104 has 0 complete cases and represents a rework path triggered after `/hw/human_review` failure.
- **Decision:** Model as a probabilistic branch in the routing logic (already captured in spec). Duration extraction uses WF_104 activity instances normally — they have valid durations even though cases don't complete.

### 6.4 Low-Count Activities
Six activities have ≤4 instances: `/dm/lower` (4), `/dm/drill` (4), `/dm/cylindrical_drill` (2), `/pm/punch_gill` (4), `/pm/punch_recesses` (2), `/pm/punch_ribbing` (2). Distribution fitting will be unreliable. Recommend:
- Report mean, std, min, max for these activities.
- Consider fixed-duration approximation or pooling with similar activities (e.g., all `/pm/*` activities may share a common distribution).

### 6.5 Concurrent Activities
Four concurrent step pairs identified (e.g., `/hbw/store_empty_bucket` || `/ov/burn`). These affect simulation logic (already in spec) but do not affect duration extraction — each activity's duration is measured independently from its own start→end timestamps.
