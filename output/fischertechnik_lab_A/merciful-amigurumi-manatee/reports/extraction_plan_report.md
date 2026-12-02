# Extraction Plan Report — Fischertechnik Lab Event Log

**Phase 3 — Parameter Extraction Planning**
**Data basis:** `eventlog_cleaned.parquet` (576 rows, 192 activity instances, 18 cases, 20 activities, 15 resources, 9 variants), window 2021-07-06 15:08:27.9 → 16:01:31.1 UTC (T = 3183.2 s).
**Service time definition:** `operation_end_time − time:timestamp` on the `start` row (verified equal to the `complete`-row timestamp for all 192 instances).

---

## 1. Extraction Items

### 1.1 Per-activity service times (primary extraction — all 20 activities)

Extracted from the 184 **successful** instances. The 8 failed instances (5× `/vgr/pick_up_and_transport`, 2× `/hbw/store_empty_bucket`, 1× `/hbw/unload`) have durations **censored at failure** and are excluded from service-time fitting; they are used only for failure-probability estimation (§1.4).

| Activity | n (success) | Machine(s) | n ≥ 10 | Fit strategy |
|---|---|---|---|---|
| `/vgr/pick_up_and_transport` | 55 | vgr_1 (37), vgr_2 (18) | yes | Parametric + resource-split check |
| `/hbw/unload` | 17 | hbw_2 | yes | Parametric |
| `/hbw/store_empty_bucket` | 15 | hbw_2 | yes | Parametric |
| `/wt/pick_up_and_transport` | 14 | wt_1 (8), wt_2 (6) | yes | Parametric + resource-split check |
| `/hw/human_review` | 14 | hw_1 | yes | Parametric (expect high CV) |
| `/ov/burn` | 13 | ov_1 (8), ov_2 (5) | yes | Parametric + resource-split check |
| `/hbw/get_empty_bucket` | 11 | hbw_1 | yes | Parametric |
| `/mm/deburr` | 9 | mm_1/mm_2 | no | Empirical |
| `/sm/transport` | 9 | sm_1/sm_2 | no | Empirical |
| `/mm/mill` | 6 | mm_1/mm_2 | no | Empirical |
| `/sm/sort` | 6 | sm_1/sm_2 | no | Empirical |
| `/ov/temper` | 5 | ov_1 | no | Empirical |
| `/mm/drill` | 4 | mm_1/mm_2 | no | Empirical |
| `/hbw/store` | 3 | hbw_1 | no | Empirical (low confidence, n=3) |
| `/mm/transport_from_to` | 2 | mm_2 | no | Fixed value (mean) |
| `/pm/punch_recesses` | 2 | pm_1 | no | Fixed value (mean) |
| `/pm/punch_ribbing` | 2 | pm_1 | no | Fixed value (mean) |
| `/dm/lower` | 2 | dm_2 | no | Fixed value (mean) |
| `/dm/cylindrical_drill` | 2 | dm_2 | no | Fixed value (mean) |
| `/pm/punch_gill` | 1 | pm_1 | no | Fixed value (single observation) |

Fit strategy per §4 (small-sample policy). For every activity, also report the comparison against `planned_operation_time` (nominal duration): if |observed mean − planned| / planned < 10% and CV < 0.15, recommend a **deterministic** parameter (planned value) instead of a fitted distribution.

### 1.2 Per-(activity, resource) vs per-activity decision

**Decision: extract per activity (primary), with a resource-split check for dual-machine activities.**

Rationale:
- Machine assignment is **deterministic per step position** (floor-suffix inheritance; vgr_2-first rule), and the spec already encodes fixed per-step resources. The simulation does not choose machines randomly, so a per-activity parameter is the natural unit.
- However, several activities run on **both** floor-1 and floor-2 machines (vgr, ov, mm, sm, wt, hbw). If floor machines are not identical twins, pooling would bias the parameter.
- **Split check:** for each activity with ≥ 2 instances on each of two machines, compare the two sub-samples (mean, CV, KS test). Split into two parameters (keyed by resource, i.e., by step position) **only if** the sub-sample means differ by > 30% or the KS test rejects at p < 0.05 with a practically visible shift. Given the small sub-samples, the bar is deliberately high to avoid over-splitting.
- Highest-risk case: `/vgr/pick_up_and_transport` (vgr_2 = first pick-up per case, 18 obs; vgr_1 = later picks, 37 obs) — the two roles may involve different travel distances. This check is mandatory, not optional.
- Single-machine activities (hbw_1, hbw_2, hw_1, pm_1, dm_2, ov_1-only `/ov/temper`, mm_2-only `/mm/transport_from_to`) need no check.

### 1.3 Per-variant service times

**Decision: pool across variants by default; variant-level comparison only where sample depth allows.**

- 192 instances over 20 activities × 9 variants → typical cell n ≈ 1–3. Per-variant fitting is not statistically supportable.
- Run a variant comparison **only** for activities with ≥ 4 instances in ≥ 2 variants (in practice: `/vgr/pick_up_and_transport`, `/hbw/unload`, `/hbw/store_empty_bucket`, `/ov/burn`, `/wt/pick_up_and_transport`, `/hw/human_review`).
- Flag (and, if confirmed, split) a variant-specific parameter only if a variant's mean deviates > 30% from the pooled mean with n ≥ 4 in that variant. Otherwise report per-variant means as review information only.

### 1.4 Failure probabilities per activity

Extracted from all 192 instances (success + failure), per activity:

| Activity | Failures / n | Point estimate |
|---|---|---|
| `/vgr/pick_up_and_transport` | 5 / 55 | 0.091 |
| `/hbw/store_empty_bucket` | 2 / 15 | 0.133 |
| `/hbw/unload` | 1 / 17 | 0.059 |
| all other 17 activities | 0 / n | 0 (use prior, §4) |

- Estimate with a **Beta(1,1) prior** (posterior mean = (f+1)/(n+2)) so zero-failure activities get a small non-zero probability instead of exactly 0; report 95% CI.
- Failure mode split (418 precondition vs 401 not authorised) recorded per activity for documentation; modelled as a single per-activity failure probability (no retry loop observed — case continues or terminates).

### 1.5 Arrival / release process

**Decision: extract a burst/gap process — never a single exponential IAT** (topology verdict: open, bursty releases; 0% of releases within 30 s of a completion; no WIP cap).

Extractions (from `scheduled`-row timestamps of each case's first activity, relative to t0):
1. **18 case release times** (raw, for validation).
2. **Burst segmentation** (7 bursts, gap threshold ≈ 300 s, consistent with topology):
   - **Burst sizes** — 7 observed values (range 1–8, mean 2.57) → empirical distribution.
   - **Intra-burst inter-arrival times** — 11 values (mean 1.59 s, median 0.91 s) → empirical.
   - **Inter-burst gaps** — 6 values (mean 377.5 s, median 299.4 s, max 800 s) → empirical; optional lognormal fit with a floor, reported alongside.
3. **First-release offset** from t0 (single value, fixed).

With n = 6–7 for bursts/gaps, parametric fitting is unreliable; **empirical resampling of the observed values is the default** (see §4).

### 1.6 Quantity / quality statistics

No batch-size or defect-count columns exist in the log, so "quantity" extraction is limited to case-level counts; "quality" = failure and early-exit rates:

1. **Throughput:** 3 completed cases (reached `/hbw/store`) in 3183.2 s; 15 released cases not completed (12 early exits + 3 right-censored).
2. **Overall failure rate:** 8 / 192 = 4.2% of instances.
3. **Per-activity failure rates:** as in §1.4.
4. **Per-variant early-exit rate:** from the 15 non-censored cases (12 early exits), cross-checked against the spec's per-variant `early_exit_probability` (low confidence — 1–2 cases per variant).
5. **Yield:** 3 / 18 = 16.7% of released cases completed.
6. **Per-variant case counts** (released and completed) for the variant-mix sanity check.

### 1.7 Secondary extraction: waiting / hand-off times (flagged, for a later phase)

The waiting-time decomposition shows **64.4% of all waiting is extraneous** (resource idle while case waits; overall mean wait 79.1 s; `/hbw/unload` mean 609 s). Service-time extraction (start→complete) does not capture this. The durations agent should **additionally** extract per-activity waiting times (`start` − `scheduled` row timestamps, 192 values) as a secondary output, so a hand-off/delay parameter can be modelled in the simulation phase. This is out of scope for the four core parameter families but is recorded here because it is the largest unmodelled time component.

---

## 2. Exclusions & Censoring Treatment

| Case group | Cases | Service times | Arrivals | Routing/variant-mix |
|---|---|---|---|---|
| Complete | 3 | included | included | included |
| Right-censored (window edge) | WF_104_21, WF_108_18, WF_109_16 | included (all their steps are fully observed) | included | **excluded** (already handled in Phase 2) |
| Early exit (interior stop) | 12 | included (all executed steps complete) | included | excluded from completion-based stats; used for early-exit rates |
| Failed instances (8) | — | **excluded from fitting** (censored at failure) | n/a | used for failure probabilities |

No left-censored cases, no preemption, no logged retries — no further exclusions needed.

---

## 3. Small-Sample & Distribution-Fitting Policy

1. **Minimum sample thresholds:**
   - **n ≥ 10:** parametric fit. Candidate families: lognormal, gamma, exponential, uniform, constant. Select by AIC; report KS/AD goodness-of-fit with an explicit small-sample caveat (tests have low power at n ≈ 10–15); 95% CI on parameters via bootstrap (1000 resamples).
   - **3 ≤ n < 10:** **empirical** (discrete) distribution — resample the observed values; report mean, CV, min/max.
   - **n < 3:** **fixed value** (observed mean); flag as low confidence.
2. **Deterministic shortcut:** if observed ≈ `planned_operation_time` (deviation < 10% and CV < 0.15), recommend a constant parameter (planned value) — preferred over a noisy fit for near-deterministic machine operations.
3. **Failure probabilities:** Beta(1,1) posterior; never report a bare 0 for zero-failure activities.
4. **Arrival process:** empirical for burst sizes (n=7), intra-burst IATs (n=11), gaps (n=6); parametric fit to gaps only as a secondary, clearly-labelled option.
5. **Bootstrap (1000 resamples)** on all derived statistics (means, rates, CIs) to reflect the 18-case base.
6. **Confidence flags:** every parameter carries a confidence tag (high: n ≥ 10 with stable fit; medium: 3 ≤ n < 10; low: n < 3 or single-variant evidence). Low-confidence parameters must be visible in the final spec.

---

## 4. Agent Deployment Recommendation

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| durations-processing-times-agent | **Yes** | 192 instances with start/end exist for all 20 activities. Extract per-activity service times (184 successful), the mandatory vgr_1/vgr_2 split check for `/vgr/pick_up_and_transport`, resource-split checks for other dual-machine activities, per-variant comparison for the 6 deep activities, per-activity failure probabilities, and (secondary) per-activity waiting times. |
| inter-arrival-times-agent | **Yes** | Release process is open and bursty (7 bursts, 6 gaps, 18 releases). Extract release times, burst sizes, intra-burst IATs, inter-burst gaps, first-release offset. A single-IAT fit would be wrong by construction. |
| quantities-quality-agent | **Yes** | No quantity/defect columns, but throughput (3/18 completed), overall and per-activity failure rates, per-variant early-exit rates, and yield are required simulation inputs and validation targets. |
| distribution-fitting-agent | **Yes** | Fits all extracted samples (service times, IATs/gaps, burst sizes, failure probabilities) under the §3 small-sample policy, including the deterministic-vs-parametric decision against `planned_operation_time`. |

**Execution order:**
1. **durations-processing-times-agent** (first — largest sample, defines the per-activity parameter set and the split decisions).
2. **inter-arrival-times-agent** and **quantities-quality-agent** (independent of each other; may run in parallel with or after step 1).
3. **distribution-fitting-agent** (last — consumes the raw samples from all three preceding agents; its outputs are the final parameter values written into the spec).

**Inputs:** `eventlog_cleaned.parquet` + typed spec (schema, window, resources, variants, control_policies, initial_state).
**Outputs:** per-activity service-time parameters (with resource/variant splits where triggered), per-activity failure probabilities, burst/gap arrival parameters, quantity/quality statistics, and a confidence-flagged parameter table.

---

## 5. Assumptions (autonomous run — best evidence, recorded)

1. Machines within a class are identical twins across floors; pooling per activity is therefore the default, with the §1.2 split check as the guard.
2. Failed-instance durations are censored and excluded from service-time fitting; failure is a Bernoulli outcome per attempt with no retry.
3. The 12 interior stops are early exits (scrap/abandonment), consistent with the Phase 2 assumption; their executed steps are valid service-time observations.
4. Burst segmentation threshold ≈ 300 s (median gap 299.4 s), consistent with the topology report's 7-burst structure.
5. Per-variant service-time differences are not expected to be material (same physical operations); the §1.3 check is a guard, not an expectation.
6. The Phase 2 open questions (early-exit semantics, retry outside the log, hbw priority intent, burst cap, vgr roles, WF_104_20 missing unload) are carried as recorded assumptions; none blocks extraction. The vgr_2-first rule is treated as a fixed role assignment (intake vs process robot) per the spec's per-step resources.

## 6. Risks / Low-Confidence Flags

- `/hbw/store` (n=3), `/pm/punch_gill` (n=1), and the five n=2 activities: fixed/empirical values only — validate against `planned_operation_time` as a plausibility anchor.
- Per-variant early-exit probabilities rest on 1–2 cases each (Phase 2 flag, unchanged).
- Burst/gap parameters rest on 6–7 observations; empirical resampling preserves the observed burstiness but cannot generalise beyond the observed range (gap max 800 s, burst max 8).
- Extraneous waiting (64.4%) is not captured by any core parameter family; the §1.7 secondary extraction is the mitigation.
