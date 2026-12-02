# Extraction Plan Report — fischertechnik_lab_B / celestial-fresh-asp

**Phase 3 deliverable.** Based on the column mapping report, topology & control-logic report, and spec sections (`log_schema`, `window`, `resources`, `variants`, `control_policies`, `initial_state`, `assumptions`).

## 1. Data basis

- 1,383 cleaned rows; **461 activity instances** (3 lifecycle rows each: `scheduled`/`start`/`complete`), **38 cases**, 20 activities, 15 resources (all capacity 1), 9 variants.
- **Actual duration** = `operation_end_time − time:timestamp` on `start` rows only (0.0–218.7 s; 0 missing end times). `complete_service_time` is NOT a processing time (includes queueing) — not used for fitting.
- **Planned duration** = `planned_operation_time` parsed to seconds (5–222 s).
- Outcomes: 452 success / 9 failure. Failures are real factory behavior and are kept.
- Window: t0 = 2021-06-30T15:24:34Z, horizon 5943.71 s; initial WIP = 0.
- Censoring: **0 right-censored, 0 left-censored** — no censored cases to exclude. The 24 interior incomplete cases are early exits (modelled in Phase 2), not truncation; they remain in all extractions.

## 2. Agent Deployment Recommendation

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| durations-processing-times-agent | **Yes** | 461 instances all have start/end → service times extractable. Also owns planned-duration extraction and retry-delay extraction (time-based failure parameters). |
| inter-arrival-times-agent | **Yes** | 38 case releases observed; topology shows a bursty two-regime open arrival process (14 bursts, gap:burst ratio 161.5) — must be extracted as burst/gap components, not a single mixed IAT. |
| quantities-quality-agent | **Yes (quality only)** | No quantity/batch-size columns exist → quantities skipped. Quality signal exists: `lifecycle:state` (9 failures / 461 instances) → extract explicit failure probabilities. |
| distribution-fitting-agent | **Yes** | Distribution review is always required: fit candidate distributions to every extracted sample (durations, planned durations, within-burst IATs, inter-burst gaps, burst sizes, retry delays) and select by goodness-of-fit. |

## 3. Extraction plan per agent

### 3.1 durations-processing-times-agent

**A. Actual processing times (primary set)**
- Source: `operation_end_time − time:timestamp` on `start` rows.
- **Grouping strategy: start at activity × resource level** (per-step resource assignment is deterministic per variant, so each instance has exactly one resource). Activities with multiple resources that need a split test (high-volume): `/vgr/pick_up_and_transport` (vgr_1 vs vgr_2), `/hbw/*` (hbw_1 vs hbw_2), `/ov/burn` (ov_1 vs ov_2), `/mm/mill`, `/mm/deburr` (mm_1 vs mm_2), `/wt/pick_up_and_transport` (wt_1 vs wt_2), `/sm/sort`, `/sm/transport` (sm_1 vs sm_2).
- **Split rule:** for each such activity, test whether duration differs measurably between its resources (e.g., two-sample test / ANOVA with effect-size check). **Split only where the difference is real and measurable**; otherwise pool to activity level.
- **Low-sample rule:** activity × resource combos with small n (n < 10) are **pooled within resource class** (e.g., mm_1+mm_2 for a given mm activity) rather than fitted separately.
- **Sample selection:** fit on the **452 successful instances only**. The 9 failed instances are excluded from the processing-time distribution (a failed attempt's duration is time-to-failure, not service time) and are used instead for failure probability and retry delay (§3.3, §3.1C).

**B. Planned durations (separate set, for comparison/validation)**
- Source: `planned_operation_time` parsed to seconds, grouped at the same activity × resource level as (A) (same pooling/split decisions).
- Extracted as its own parameter set — NOT mixed with actuals. Used downstream to compare planned vs. actual (bias, scale factor) and to validate fitted distributions.

**C. Retry delays (failure/rework time parameters)**
- For each of the 9 failed instances that was retried on the same resource (same case, same activity, same resource, later `start` row): **retry delay = retry start time − failure time** (failure time = `operation_end_time` on the failed instance's `start` row).
- The 3 unretried failures (failure-terminated cases WF_102_16, WF_102_17, WF_104_9) have no retry delay; they contribute only to failure probability.
- Expected n ≈ 6 → **pool across activities** into one retry-delay sample (note low n in the report).

### 3.2 inter-arrival-times-agent

- **Use all 38 cases**, including the 3 failure-only cases (WF_102_16, WF_102_17, WF_104_9) — arrivals are real system inputs regardless of outcome.
- Release time per case = timestamp of its first `scheduled` row (`/hbw/unload`), relative to t0.
- **Extract three components of the bursty process** (per topology §5.3; do NOT use the mixed mean IAT):
  1. **Within-burst IATs** (observed mean 2.44 s) — fit a distribution.
  2. **Inter-burst gaps** (observed mean 394.7 s) — fit a distribution.
  3. **Burst sizes** (observed mean 2.71, max 9, 14 bursts) — fit a discrete distribution.
- Burst segmentation: re-derive bursts from the IAT sequence using a threshold between the two regimes (e.g., a gap multiple of the within-burst scale); report the chosen threshold and resulting burst count (expect ≈14).
- Release rule is **open** (no WIP cap, no completion trigger — lift 0.86 within 5 s): no conditional arrival parameters needed.

### 3.3 quantities-quality-agent (quality only)

- **Quantities: skipped** — no quantity, batch-size, or demand columns exist in the log (verified in column mapping).
- **Failure probability:** per activity (and per activity × resource where the durations agent split a group), p_failure = failed instances / total instances. Overall baseline: 9/461 ≈ 0.0195.
- Report which activities carry the failures (expected: `/vgr/pick_up_and_transport` and others per the 9 failure rows); activities with 0 failures get p = 0 with a small-sample caveat (report exact counts, e.g., 0/12).
- Failure is modelled as **retry-on-same-resource with delay** (context rule) — the delay parameter comes from §3.1C; no separate rework-loop parameters needed.

### 3.4 distribution-fitting-agent

- Fit candidate distributions (e.g., exponential, lognormal, gamma, Weibull, uniform, and discrete analogues for burst sizes) to each extracted sample:
  - processing-time samples per final group (activity or activity × resource, per §3.1A split/pool decisions),
  - planned-duration samples per group (§3.1B),
  - within-burst IATs, inter-burst gaps, burst sizes (§3.2),
  - pooled retry delays (§3.1C).
- Selection by goodness-of-fit (e.g., KS/AIC) with a minimum-sample guard: samples with n < 10 get a flagged fit (report parameters but mark low-confidence; retry delays and some low-volume activities fall here).
- Output: per-sample chosen distribution + parameters + fit statistics, plus a planned-vs-actual comparison table (mean/median ratio per group).

## 4. Exclusions and edge cases

| Item | Decision | Why |
|---|---|---|
| Censored cases | None to exclude | 0 right/left-censored; all 461 instances have complete start→end. |
| 24 interior incomplete cases | **Kept** in all extractions | Early exits, not truncation (no window-edge overlap); already modelled as variant early-exit probabilities in Phase 2. |
| 3 failure-terminated cases (WF_102_16, WF_102_17, WF_104_9) | **Kept** in arrivals, durations (as failures), and variant mix | Genuinely released; excluded only from early-exit estimation (Phase 2, already done). |
| 9 failed instances | Excluded from processing-time fit; used for failure probability + retry delay | Time-to-failure ≠ service time; failures modelled as Bernoulli + retry. |
| `complete_service_time` | Not used for fitting | Includes queueing delay; reference metric only. |
| Mixed mean IAT | Not used | Arrival process is two-regime bursty; mixed mean would misrepresent both regimes. |

## 5. Assumptions (autonomous-mode resolutions)

1. **Failed attempts excluded from service-time fitting** — standard practice; the 452 successes define the processing-time distribution, failures are a separate Bernoulli + retry-delay mechanism.
2. **Retry-delay pooling across activities** — expected n ≈ 6 is too small for per-activity fits; one pooled sample is the best available estimate (flagged low-confidence).
3. **Split threshold for activity × resource** — a resource split is kept only if the statistical test shows a measurable difference (p < 0.05 with a practical effect-size check); otherwise pool to activity level. Low-n combos (n < 10) pool within resource class regardless.
4. **Burst segmentation threshold** — chosen as a multiple of the within-burst IAT scale separating the two regimes; the resulting burst count should reproduce ≈14 bursts (topology evidence).
5. **Planned durations are a validation set, not a simulation input** — extracted per the context rule for comparison; the simulation uses fitted actuals.
