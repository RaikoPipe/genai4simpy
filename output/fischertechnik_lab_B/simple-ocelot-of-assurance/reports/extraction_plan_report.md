# Extraction Plan — Fischertechnik Lab B (Phase 4)

**Input**: `work_files/eventlog_cleaned.parquet` (1,383 rows; 461 activity instances × 3 lifecycle rows; 38 cases; 9 variants; 20 activities; 15 machines; window 2021-06-30 15:24:34 → 17:03:37 UTC, ~99 min).
**Time semantics (from Phase 1)**: service time = `operation_end_time` − `time:timestamp` on the **start** row. `complete_service_time` includes queueing + finalisation and is **not** used for service-time fitting.

## 1. Extraction Tasks

### E1 — Service times per activity (always)
- **Grouping: per activity × resource.** Per-step resource assignment is deterministic (100% on one machine per variant step), but the same activity name runs on different machines with different nominal times (e.g. `/vgr/pick_up_and_transport` on vgr_1 vs vgr_2, planned 40/46/47 s; `/mm/drill` 12 s vs 22 s; `/sm/sort` 11 s vs 12 s). Per-activity × resource is therefore the correct granularity; each group is a single machine, so no within-group machine mixing.
- **Exclusions**:
  - **9 failed instances** (418/401) excluded from the service-time distributions — they represent a failure mode, not normal processing; handled separately in E2.
  - **No censored cases** (0 right/left censored; 24 interior early exits are genuine process exits, not truncation) — no censoring-based exclusion needed.
- **Edge cases to flag for the fitter**:
  - 6 `/hw/human_review` instances with 0 s observed service time (immediate/no-wait reviews) — keep in sample; consider a point mass at 0 or a two-component mixture rather than forcing a single continuous distribution.
  - 43 instances where the complete-row `operation_end_time` lags by up to ~31 s (machine finalisation) — ignored by construction since only the start-row service time is used; assumed not to occupy the machine (see Assumptions).
  - Small groups (e.g. `/dm/lower` n≈8, `/pm/*` n≈13) — expect wide confidence intervals; prefer simple distributions (e.g. constant/normal with floor, or gamma) and report fit uncertainty.

### E2 — Failure probabilities (small-sample, per activity)
- 9 failed instances out of 461 (418 = precondition not met, 401 = not authorised). 4 are retried as a new instance of the same activity; 5 lead to case abandonment (already captured by the spec's early-exit probabilities).
- Extract per-activity failure counts/rates (e.g. `/hbw/unload`, `/vgr/pick_up_and_transport`, `/wt/pick_up_and_transport`). With n=9 overall, per-activity rates are noisy: report raw counts and a smoothed/conservative per-activity rate (e.g. add-one smoothing or a single pooled rate for activities with <2 failures). Model as per-step Bernoulli failure with retry-once-then-abandon behaviour consistent with the observed 4-retry/5-abandon split.

### E3 — Arrival / release process (always)
- Release control is **open** (no WIP cap, no completion trigger) and **bursty, two-regime** — do **not** fit a single IAT distribution to the mixed stream (mixed mean 140.3 s, cv 2.0 would be wrong).
- Arrival time per case = first `scheduled` timestamp of the case. Use **all 38 cases** (no window-edge censoring).
- Extract three components:
  1. **Burst size** (cases per burst; 14 bursts, mean 2.71, max 9) — fit a discrete distribution (e.g. geometric/negative-binomial or empirical).
  2. **Burst IAT** (within-burst inter-arrival; mean 2.44 s, median 1.44 s) — fit a continuous distribution (e.g. exponential/gamma).
  3. **Gap IAT** (between bursts; mean 394.7 s, median 294.1 s, max 1336.6 s) — fit a continuous distribution (e.g. lognormal/gamma).
- Variant mix: use the 9 variant shares from all 38 cases (already in spec; no re-estimation needed, but the arrival agent should confirm the shares are stable).

### E4 — Quantities / quality (skip)
- **No quantity columns exist** (each case is exactly one workpiece; no batch sizes).
- **No quality-outcome column exists**: the green-button flag was dropped in Phase 1 (sparse, not needed), and the only quality signal — cases exiting at `/hw/human_review` (13/24) — is already captured by the spec's per-variant early-exit probabilities. Nothing further to extract.

### E5 — Distribution review (always)
- For every fitted distribution (E1 service times, E3 arrival components): report candidate distributions, fit statistics (e.g. KS/AIC), and a recommended distribution with parameters; sanity-check against `planned_operation_time` (observed mean ≈ planned − 21 s is expected, since planned includes setup/finalisation).
- Flag any group where no candidate fits acceptably (small n) and recommend a fallback (empirical/constant).

## 2. Agent Deployment Recommendation

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| durations-processing-times-agent | **Yes** | Start/end exist for all 461 instances. Fit service times per activity × resource (20 activities, 15 machines), excluding the 9 failed instances; flag the 6 zero-second `/hw/human_review` cases and small-n groups. |
| inter-arrival-times-agent | **Yes** | Open, bursty two-regime release: extract burst size, burst IAT, and gap IAT from all 38 case arrival times; explicitly avoid a single mixed-IAT fit. |
| quantities-quality-agent | **No** | No quantity or quality columns in the cleaned log; 1 workpiece per case; quality-gate exits already modelled via early-exit probabilities in the spec. |
| distribution-fitting-agent | **Yes** | Fit and review distributions for all E1 service-time groups and the three E3 arrival components; report fit quality and fallbacks for small-n groups. |

## 3. Assumptions (autonomous run — noted, not asked)

1. Failed instances (9) are excluded from service-time fitting and modelled separately as per-step failure probability with retry/abandonment; their short observed service times are not representative of normal processing.
2. The up-to-31 s machine finalisation lag on complete rows does not occupy the machine; start-row service time is the machine busy time.
3. The 6 zero-second `/hw/human_review` instances are genuine immediate passes (kept in sample, mixture allowed), not data errors.
4. Per-activity × resource grouping is used even though assignment is deterministic, because the same activity name spans machines with different nominal durations.
5. Per-activity failure rates with <2 observed failures are pooled/smoothed rather than taken at face value.
6. Burst/gap regime split (14 bursts) is taken from the Phase 2 release-control detection; the arrival agent refits the three components rather than re-detecting regimes.
