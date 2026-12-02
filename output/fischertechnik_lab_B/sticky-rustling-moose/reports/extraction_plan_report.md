# Extraction Plan — Fischertechnik Lab B (Phase 4)

**Basis:** cleaned lifecycle log (1,383 rows → 461 activity instances, 38 cases, 20 activities, 15 resources, 9 failures; window 2021-06-30 15:24:34 → 17:03:37 UTC, 5,943.7 s). No case overlaps a window edge (0 left/right-censored, initial WIP = 0), so **no censored cases** need exclusion for duration estimation.

## 1. Extraction Tasks

### T1 — Actual service times (per activity)
- **Duration definition:** `operation_end_time` − `time:timestamp` on `start` rows only (authoritative per column mapping; `complete_service_time` includes queueing and is **not** used).
- **Grouping strategy:** start at **activity × resource** level (topology shows resource-specific behaviour: e.g. `/vgr/pick_up_and_transport` runs on both vgr_1 (85 instances class-wide) and vgr_2 (42); `/ov/burn` on ov_1 (35) and ov_2 (12); `/wt/pick_up_and_transport` on wt_1 (27) and wt_2 (14); `/mm/mill` and `/mm/deburr` on mm_1 (37) and mm_2 (17); `/sm/sort` and `/sm/transport` on sm_1 (23) and sm_2 (14); hbw activities split hbw_1 (30) / hbw_2 (74)).
  - For each activity present on ≥2 resources of the same class, test whether the duration difference between resources is **real and measurable** (statistically distinguishable *and* practically material, e.g. ≥10% in median). **Split only where the difference passes both tests**; otherwise collapse to the activity level.
  - **Low-sample combos (n < 15): pool within resource class** — i.e. collapse the activity's samples across the class's resources (e.g. `/ov/burn` ov_1+ov_2 → 47; `/wt/pick_up_and_transport` wt_1+wt_2 → 41; `/sm/sort` sm_1+sm_2 → 37; `/mm/mill` mm_1+mm_2 → 54; `/mm/deburr` mm_1+mm_2 → 54).
  - Single-resource classes with small totals: `pm_1` (13 instances, 3 punch activities) and `dm_2` (8 instances, 2 activities) stay at activity level with a **small-sample flag**; for `dm` (n=8 total) a class-level pooled estimate (n=8) is reported as fallback.
- **Failure handling in T1:** service-time distributions are estimated from **successful instances only**. The 9 failed attempts are kept in a separate failed-attempt duration set (reported, not pooled into the success distribution).
- **Exclusions:** the 3 failure-termination cases (WF_104_9, WF_102_16, WF_102_17) are excluded from routing/variant-mix estimation (already in spec) but their **failed attempts remain in the failure-probability estimation (T4)**; their failed-attempt durations go to the failed-attempt set only.

### T2 — Planned durations (separate set, for validation)
- Extract `planned_operation_time` (parsed to seconds, 5–222 s) per **activity × resource** with the same grouping/pooling rules as T1.
- Output: planned vs. actual comparison per activity (mean/median ratio, bias, spread) to validate the actual-duration fits and flag activities where the plan is systematically off.

### T3 — Inter-arrival times (case releases)
- **Use all 38 cases**, including the 3 failure-termination cases — arrivals are real system inputs regardless of case outcome.
- Extract release timestamps (first `scheduled` per case) and fit the **burst/gap structure** identified in the topology report (14 bursts, mean burst size 2.7, within-burst IAT mean 2.4 s; gaps mean 394.7 s, median 294.1 s; gap-to-burst ratio ≈ 161.5):
  - burst size distribution,
  - within-burst inter-arrival distribution,
  - gap (between-burst) distribution.
- Do **not** fit a single mean IAT (would destroy the two-regime structure).

### T4 — Failure / rework parameters (explicit, not deferred to manual modeling)
- **Failure probability per activity:** failures / total attempts (attempts = successes + failures, counting retries as attempts). Observed: 6× `/wt/pick_up_and_transport`, 2× `/hbw/store_empty_bucket`, 1× `/vgr/pick_up_and_transport` (WF_102_16), 1× `/hbw/unload` (WF_104_9 or WF_102_17).
- **Retry delay:** for the 6 `/wt/pick_up_and_transport` failures each followed by an immediate retry on the same resource, extract delay = retry `start` − failure `complete` (per resource where separable, else pooled wt class).
- **Retry vs. no-retry:** the 2 `/hbw/store_empty_bucket` failures were **not** retried (case proceeded, step effectively skipped) — report as a failed-attempt-without-retry event; with n=2, report the count rather than a fitted probability.

### T5 — Distribution fitting
- Fit candidate distributions (e.g. exponential, lognormal, gamma, Weibull, constant + noise) to: (a) actual service times per activity (grouped per T1), (b) burst-size / within-burst IAT / gap distributions (T3), (c) retry delays (T4), (d) planned durations (T2, for comparison only).
- Report fit statistics (e.g. KS/AIC) and selected distribution + parameters per quantity; flag small-sample fits (dm, pm, retry delays n=6) as low-confidence.

## 2. What Is Skipped and Why
- **Quantities/quality extraction: skipped** — the log contains no quantity, batch-size, or quality/defect columns (only binary success/failure state, handled in T4).
- **Queueing/waiting-time extraction: skipped** — waiting is modelled via the control policies already in the spec (hbw priority queue, vgr FIFO, open bursty release, 5 concurrent pairs); the 47.9% "extraneous" wait (hand-off/transport delay) is not a service-time parameter and is not extracted here.
- **Censored-case exclusion: none needed** — no case overlaps a window edge.

## 3. Agent Deployment Recommendation (Phase 4)

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| durations-processing-times-agent | **Yes** | 461 instances with complete start/end; activity × resource grouping with split/pool rules (T1), planned-duration set (T2), failure probabilities + retry delays (T4). |
| inter-arrival-times-agent | **Yes** | 38 releases with clear two-regime burst/gap structure; must use all 38 cases incl. the 3 failure-termination cases (T3). |
| quantities-quality-agent | **No** | No quantity or quality columns exist in the log; nothing to extract. |
| distribution-fitting-agent | **Yes** | Fit service times, arrival components, retry delays, and planned durations; flag small-sample fits (T5). |

## 4. Open Items (see QUESTIONS FOR USER)
- Treatment of failed-attempt durations (separate distribution vs. success-only).
- dm class pooling (n=8 across 2 activities).
- Whether a retry/no-retry probability is wanted for the 2 non-retried hbw failures.
