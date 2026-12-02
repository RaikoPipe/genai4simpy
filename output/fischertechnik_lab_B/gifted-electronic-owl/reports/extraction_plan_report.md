# Extraction Plan — fischertechnik_lab_B (gifted-electronic-owl)

**Data:** `work_files/eventlog_cleaned.parquet` (1,383 rows, lifecycle layout; 38 cases, 461 activity instances, 9 variants, 20 activities, 15 single-capacity machines). Window 2021-06-30 15:24:34 → 17:03:37 UTC (~99 min). No censored cases (initial WIP = 0; every instance has scheduled/start/complete rows).

## 1. Extraction Items

### 1.1 Service times per activity (required)
- **Definition:** observed service time = `time:timestamp` of the `complete` row − `time:timestamp` of the `start` row. **Do not use `operation_end_time`** (it is the *planned* end, median 1.2 s early).
- **Grouping:** primary key = activity (20 activities). Secondary key = activity × resource **only for the six classes where the same activity runs on both machines** (vgr, hbw, ov, wt, mm, sm — e.g. `/ov/burn` on ov_1 and ov_2, `/vgr/pick_up_and_transport` on vgr_1/vgr_2). The topology shows resource-specific assignment by variant (burn → ov_1 for WF_101/103/109, ov_2 otherwise), so per-machine estimates are needed to decide whether machines can be pooled; pool if the two machines' samples are statistically indistinguishable. Single-machine activities (pm_1, dm_2, hw_1) need no split.
- **Exclusions:** the 9 failed instances (HTTP 418/401) are **excluded from service-time fitting** — a rejected attempt is a different process (likely short, precondition check) and is modelled separately as a failure probability + retry. Early-exit cases are **not** excluded: their completed steps are valid service-time observations.
- **Cross-check:** compare observed service times against `planned_operation_time` (nominal, 22 distinct values; burn has 2 values by size/thickness) to decide per activity whether a constant (planned) or a fitted distribution is the better model.

### 1.2 Arrival / release process (required)
- **Definition:** release time of a case = `time:timestamp` of the `scheduled` row of its first activity (`/hbw/unload` on hbw_2). Single release stream (all 38 cases enter via hbw_2).
- **Extraction:** the release process is open and bursty (no WIP cap, no completion-triggered release), so extract the **two-regime structure**, not the mixed mean IAT (140.3 s):
  1. burst segmentation (14 bursts observed),
  2. burst-size distribution (observed mean 2.7, range 1–9),
  3. intra-burst IAT distribution (observed mean ~2.4 s),
  4. inter-burst gap distribution (observed mean ~394.7 s, median ~294.1 s).
- **Exclusions:** none (no censored releases; all 38 releases fully observed).

### 1.3 Quantities / quality statistics (required — quality only)
- **Quantities:** no quantity/batch-size columns exist in the cleaned log (one workpiece per case) → **skip quantity extraction**.
- **Quality statistics to extract:**
  1. **Variant shares** (9 variants; verify the spec values, e.g. WF_101 = 0.158 … WF_1107 = 0.053).
  2. **Early-exit (rejection) probabilities** per variant and per exit point — 24/38 cases exit early, dominant exit after successful `/hw/human_review` (quality gate). Verify spec values (e.g. WF_103/WF_109 p = 1.0 after review; WF_105 p = 0.5 after `/sm/sort`).
  3. **Failure probabilities** per activity (9 failures / 461 instances ≈ 1.95% overall; 7× 418 precondition, 2× 401 not authorised) and per case (6 cases affected). Samples are sparse → report per-activity counts and rates with a small-sample caveat; use a conservative pooled rate for activities with 0–1 failures.
  4. **Retry behaviour:** confirm retries are new instances of the same activity on the same resource (re-enter the queue) — needed to validate the retry model, not a fitted parameter.

### 1.4 Distribution review (required)
- Fit candidate distributions to: (a) service times per activity (and per activity × resource where split), (b) intra-burst IAT, (c) inter-burst gap, (d) burst size.
- For each, report best-fit distribution + parameters, goodness-of-fit evidence, and the constant/planned-value alternative (from `planned_operation_time`) where applicable.
- **Not fitted:** waiting times — they are emergent from queueing + the hbw priority rule (store > get_empty_bucket > store_empty_bucket > unload) and vgr FIFO, not exogenous parameters. The large `/hbw/unload` wait (mean 385.6 s) is a validation target for the simulation, not an input.

## 2. Agent Deployment Recommendation

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| durations-processing-times-agent | **Yes** | 461 complete instances with start/complete timestamps; extract service times per activity, with activity × resource split for vgr/hbw/ov/wt/mm/sm; exclude the 9 failed instances; cross-check against `planned_operation_time`. |
| inter-arrival-times-agent | **Yes** | Open bursty release (14 bursts); extract burst sizes, intra-burst IAT, inter-burst gaps from first-activity scheduled timestamps. |
| quantities-quality-agent | **Yes** | No quantity columns (skip quantities), but quality stats are needed: variant shares, per-variant/per-exit-point early-exit probabilities, per-activity failure probabilities (418/401), retry confirmation. |
| distribution-fitting-agent | **Yes** | Fit and select distributions for service times, intra-burst IAT, inter-burst gaps, burst sizes; evaluate constant (planned) vs fitted alternatives. |

## 3. What Is Skipped and Why
- **Quantity extraction** — no quantity/batch columns in the log; one workpiece per case.
- **Waiting-time fitting** — emergent from resource contention and the hbw priority queue; used only as a simulation validation metric.
- **Failed instances in service-time fitting** — different process (rejection); modelled via failure probability + retry instead.
- **Censored-case handling** — none needed: initial WIP 0, no left/right-censored cases, all 461 instances complete.
- **WF_103 / WF_109 post-review tails** — no complete cases observed; tails are inferred from sibling variants (spec assumption), so nothing to extract for them.

## 4. Assumptions (recorded)
1. Observed service time = `complete.ts − start.ts`; `operation_end_time` is the planned end and is not used as the observed end.
2. Early exits after a successful step (dominantly after `/hw/human_review`) are quality-gate rejections/scrap, not truncation.
3. Failed instances (418/401) are excluded from service-time distributions; failure is modelled as a per-activity probability with retry as a new queue entry on the same resource.
4. Burst/gap parameters describe this single 99-min window; bursts are modelled as observed (batch-release hypothesis not resolvable from the log).
5. Per-activity failure rates with 0–1 observed failures use a pooled/conservative estimate rather than the raw rate.
6. Machines of the same class are pooled for service times unless the activity × resource split shows a statistically meaningful difference.
