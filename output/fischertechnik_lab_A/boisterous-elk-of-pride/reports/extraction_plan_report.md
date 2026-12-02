# Extraction Plan Report — fischertechnik_lab_A / boisterous-elk-of-pride

**Phase 3 — Parameter Extraction Planning**
**Data:** `work_files/eventlog_cleaned.parquet` — 576 rows / 192 activity instances / 18 cases / 9 variants / 20 activities / 15 resources; window 2021-07-06 15:08:27.914 → 16:01:31.117 UTC (horizon ≈ 3183 s).
**Inputs:** column mapping report (lifecycle schema confirmed, 0 missing ends), topology report (routing, queue discipline, arrivals, censoring), simulation spec (`variants`, `control_policies`, `initial_state`, `assumptions`).

---

## 1. Extraction Decisions

| Parameter | Needed? | Basis |
|---|---|---|
| Service times per activity | **Yes** | Start/end timestamps exist for all 192 instances (`enabled_observed_frac = 1.0`, `end_missing = 0`). Service time = `operation_end_time` − `time:timestamp` on the `start` row (verified semantics; mean ≈ 32 s, max ≈ 246 s). |
| Failure probabilities per activity | **Yes** | 8 of 192 instances failed (7× HTTP 418 "precondition not met", 1× HTTP 401 "not authorised"); each retried as a new instance. Per-activity failure rates are estimable but sparse (see §4). |
| Arrival / release process | **Yes** | Open, bursty releases: 18 releases in 7 bursts of size 1–8 (mean 2.57); within-burst IAT mean 1.59 s (median 0.91 s); between-burst gap mean 377.5 s (median 299 s); gap-to-burst ratio ≈ 237. No completion-triggered release (0% within 30 s of a completion). A single mixed-mean IAT would be wrong — a two-level burst/gap process is required. |
| Quantity / quality statistics | **No** | The log contains no quantity or quality columns (no batch sizes, no defect/rework counts). `parameters` holds positions/slots/NFC flags only — activity parameters, not quantities. Nothing to extract. |
| Distribution review | **Yes** | Final pass over all fitted distributions (service times, arrival components, failure rates) for shape sanity, small-sample flags, and simulation-readiness. |

## 2. Grouping Strategy

**Service times — per activity (20 activities), not per activity × resource.**
- The topology shows the two floors are used *sequentially per case* (early steps on `_2`, later steps on `_1`), not as interchangeable parallel copies, and shows **no resource-specific service-time behaviour** — only resource-specific *queue discipline* (hbw priority) and *routing*.
- With 192 instances over 20 activities (≈ 10 per activity on average), splitting by floor would leave 2–5 observations per cell — too few for reliable fits.
- **Diagnostic:** for each activity observed on both floors, compare `_1` vs `_2` service-time samples (e.g., Welch t-test / effect size). Split into per-resource parameters **only** if a difference is found *and* the cell sample supports it; otherwise one distribution per activity, applied to all machines of that class.

**Arrivals — two-level (burst) process, single system level.**
- Level 1: burst size (observed 1–8, mean 2.57, n = 7 bursts).
- Level 2a: within-burst inter-arrival times (n ≈ 11, mean 1.59 s).
- Level 2b: between-burst gaps (n = 6–7, mean 377.5 s).
- No per-variant or per-resource arrival split: releases are system-level and variant assignment is independent of release timing (variant shares estimated separately in the topology phase).

**Failure probabilities — per activity, pooled fallback.**
- Estimate P(failure) per activity from instance outcomes; where an activity has 0–1 failures, report the per-activity estimate with a small-sample flag and provide the pooled overall rate (8/192 ≈ 4.2%) as the fallback for simulation.

## 3. Exclusions

- **3 right-censored cases** (`WF_104_21`, `WF_108_18`, `WF_109_16`; last activity ends 0–43 s before window end): excluded from **case-level** estimation — routing, variant mix, early-exit probabilities (already handled in the topology phase; recorded in `initial_state.excluded_from_estimation`).
- **Their fully completed activity instances remain in the service-time and arrival samples**: every one of their instances is a complete scheduled→start→complete triple with observed start/end, so instance-level service times and release timestamps are valid observations. Excluding them would discard complete data without censoring justification.
- **12 interior-stopping cases** (genuine early exits, verified complete last instances, 175–2102 s before window end): **not** excluded — all their instances are complete and contribute to service-time and failure-rate estimation. Their early-exit behaviour is already captured in the spec via per-variant `early_exit_probability` / `early_exit_after_n_steps` and is not re-estimated here.
- **Failed instances in service-time fitting:** fit service-time distributions on **successful** instances only; report failed-instance durations separately (a precondition check that fails fast may not share the success duration distribution). Failure probability is estimated from the success/failure outcome of all instances.

## 4. Agent Deployment Recommendation

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| durations-processing-times-agent | **Yes** | 192 instances with fully observed start/end; service times per activity + per-activity failure probabilities (8/192 failures) are the core machine parameters. |
| inter-arrival-times-agent | **Yes** | Release process is open and bursty (7 bursts, two distinct IAT regimes, gap/burst ratio ≈ 237); requires a dedicated two-level burst/gap fit, not a single IAT distribution. |
| quantities-quality-agent | **No** | No quantity or quality columns exist in the log (verified in column mapping); nothing to extract. |
| distribution-fitting-agent | **Yes** | Final review of all fitted distributions (service times, burst size, within-burst IAT, between-burst gaps, failure rates): shape sanity, small-sample flags, and simulation-readiness check. |

### Scope & focus per deployed agent

**durations-processing-times-agent**
- Fit a service-time distribution per activity (20 activities) on successful instances, using start-row service-time semantics.
- Run the floor-split diagnostic per activity (compare `_1` vs `_2`); emit per-resource parameters only where justified (§2).
- Estimate per-activity failure probabilities with small-sample flags; provide pooled fallback rate (≈ 4.2%).
- Report failed-instance durations separately; do not mix them into success fits.
- Cross-check fits against `planned_operation_time` (nominal) as a sanity reference, not as a target.

**inter-arrival-times-agent**
- Fit the three arrival components: burst size (n = 7), within-burst IAT (n ≈ 11), between-burst gap (n ≈ 6–7).
- Validate the two-regime structure (gap/burst ratio ≈ 237) before fitting; do not collapse to a single IAT distribution.
- Flag all three fits as small-sample; recommend conservative (e.g., empirical or low-k) choices where parametric fits are unstable.
- Confirm no completion-triggered release component is needed (evidence: 0% of releases within 30 s of a completion).

**distribution-fitting-agent**
- Review every distribution produced by the two agents above: goodness-of-fit, tail behaviour, minimum sample size per cell.
- Check service-time fits for bimodality (e.g., fast-failed precondition checks leaking into success samples, or setup-dominated vs run-dominated durations).
- Verify arrival-component fits reproduce the observed burst structure (burst sizes 1–8, mean gap ≈ 377 s) in a quick replay.
- Produce the final parameter table for simulation build, with confidence flags per parameter.

## 5. Risks & Caveats

1. **Small samples everywhere:** 192 instances / 20 activities (≈ 10 per activity), 7 bursts, 6–7 gaps, 8 failures. All fits will carry small-sample uncertainty; the distribution-fitting-agent must flag this explicitly rather than overfit.
2. **Floor-split diagnostic may be underpowered:** with 2–5 observations per floor per activity, a real floor effect could be missed. Accept per-activity pooling as the default; revisit if simulation validation shows systematic floor-level bias.
3. **Extraneous waiting (64% overall):** most waiting is hand-off/transport/release latency, not queue contention (topology §4.3). Service-time fits must use start-row durations only (queueing excluded by construction); the hand-off latency itself is a separate simulation-build concern, not an extraction target here.
4. **Failure/retry mechanism:** the topology deliberately does not model *why* preconditions fail; extraction only supplies per-activity failure probabilities. Modelling the retry loop is a simulation-build decision.
5. **Early-exit and variant-mix parameters are already fixed** in the spec (topology phase, low confidence, 1–2 cases per variant); extraction does not re-estimate them.
