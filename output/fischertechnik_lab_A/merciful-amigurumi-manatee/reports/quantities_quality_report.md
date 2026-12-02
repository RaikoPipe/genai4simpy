# Quantities & Quality Report — Fischertechnik Lab Event Log

**Phase 4 — Quantity & quality statistics extraction**
**Data basis:** `eventlog_cleaned.parquet` (576 rows, 192 activity instances, 18 cases, 9 variants), window 2021-07-06 15:08:27.9 → 16:01:31.1 UTC (T = 3183.2 s).
**Scope note:** No batch-size or defect-count columns exist in the log, so "quantity" = case-level counts (throughput, yield, variant mix) and "quality" = failure and early-exit rates, per extraction plan §1.6. These statistics are **simulation inputs and validation targets only** — they are not written into a spec section.
**Method:** point estimates from the full log; 95% CIs via (a) non-parametric bootstrap, 1000 resamples (seed 42), resampling at the natural unit (instances for failure rates, cases for case-level rates), and (b) Beta(1,1) posterior for failure probabilities (plan §3.3). Confidence flags per plan §3.6.

---

## 1. Case-level classification (basis for all case-level rates)

18 released cases, classified by terminal state:

| Status | n | Cases |
|---|---|---|
| Completed (reached `/hbw/store`) | 3 | WF_101_30, WF_102_31, WF_1106_22 |
| Early exit (interior stop, last event ≥ 175 s before window end) | 12 | WF_103_29, WF_105_21, WF_104_20, WF_1106_21, WF_108_17, WF_1107_16, WF_109_15, WF_105_22, WF_103_30, WF_101_31, WF_102_32, WF_1107_17 |
| Right-censored (released at window edge; last event within 43 s of window end) | 3 | WF_104_21 (42.7 s), WF_108_18 (41.3 s), WF_109_16 (0.0 s) |

Verification:
- No instance is in-progress at window end (all 192 instances have a `complete` row), so the 3 right-censored cases are identified by release timing (last event within 43 s of window end), consistent with the Phase 2 classification.
- **All 12 early exits stop exactly at a spec-defined early-exit position** (matching `early_exit_after_n_steps` and/or `early_exit_after` for their variant) — 12/12. This strongly supports the early-exit semantics (probabilistic stop after a named step) encoded in the spec's `variants` section.
- Completed-case flow times (release → `/hbw/store` start): WF_101_30 = 551.1 s, WF_102_31 = 681.6 s, WF_1106_22 = 1445.7 s (mean 892.8 s; the third case's long flow time is driven by queueing, cf. plan §1.7).

## 2. Throughput

- **3 completed cases in 3183.2 s → 3.39 cases/h** (raw; no CI — fixed window, 3 events).
- 15 of 18 released cases did not complete (12 early exits + 3 right-censored).
- Confidence: **low** (n = 3 completions). Throughput is a validation target, not a fitted input.

## 3. Overall failure rate

- **8 / 192 = 4.17%** of activity instances failed.
- Bootstrap 95% CI (1000 resamples on instances): **[1.56%, 7.29%]**.
- Beta(1,1) posterior: mean 4.64%, 95% CI [2.15%, 8.00%].
- Confidence: **medium** (n = 192 instances, but only 8 failures; the CI is wide relative to the point estimate).

## 4. Per-activity failure rates

Cross-check vs extraction plan §1.4 (the durations agent's planned table): **exact match** — 5/55, 2/15, 1/17, all others 0. (The durations agent's own report was not yet on disk at extraction time; the plan table is the reference.)

| Activity | Failures / n | Raw rate | Beta(1,1) posterior mean | Beta 95% CI | Confidence |
|---|---|---|---|---|---|
| `/vgr/pick_up_and_transport` | 5 / 55 | 9.09% | 10.53% | [4.03%, 19.62%] | medium |
| `/hbw/store_empty_bucket` | 2 / 15 | 13.33% | 17.65% | [4.05%, 38.35%] | low–medium |
| `/hbw/unload` | 1 / 17 | 5.88% | 10.53% | [1.38%, 27.29%] | low |
| `/hw/human_review` | 0 / 14 | 0 | 6.25% | [0.17%, 21.80%] | low (prior-dominated) |
| `/wt/pick_up_and_transport` | 0 / 14 | 0 | 6.25% | [0.17%, 21.80%] | low (prior-dominated) |
| `/ov/burn` | 0 / 13 | 0 | 6.67% | [0.18%, 23.16%] | low (prior-dominated) |
| `/hbw/get_empty_bucket` | 0 / 11 | 0 | 7.69% | [0.21%, 26.46%] | low (prior-dominated) |
| `/mm/deburr` | 0 / 9 | 0 | 9.09% | [0.25%, 30.85%] | low (prior-dominated) |
| `/sm/transport` | 0 / 9 | 0 | 9.09% | [0.25%, 30.85%] | low (prior-dominated) |
| `/mm/mill` | 0 / 6 | 0 | 12.50% | [0.36%, 40.96%] | low (prior-dominated) |
| `/sm/sort` | 0 / 6 | 0 | 12.50% | [0.36%, 40.96%] | low (prior-dominated) |
| `/ov/temper` | 0 / 5 | 0 | 14.29% | [0.42%, 45.93%] | low (prior-dominated) |
| `/mm/drill` | 0 / 4 | 0 | 16.67% | [0.51%, 52.18%] | low (prior-dominated) |
| `/hbw/store` | 0 / 3 | 0 | 20.00% | [0.63%, 60.24%] | low (prior-dominated) |
| `/dm/cylindrical_drill` | 0 / 2 | 0 | 25.00% | [0.84%, 70.76%] | low (prior-dominated) |
| `/dm/lower` | 0 / 2 | 0 | 25.00% | [0.84%, 70.76%] | low (prior-dominated) |
| `/mm/transport_from_to` | 0 / 2 | 0 | 25.00% | [0.84%, 70.76%] | low (prior-dominated) |
| `/pm/punch_recesses` | 0 / 2 | 0 | 25.00% | [0.84%, 70.76%] | low (prior-dominated) |
| `/pm/punch_ribbing` | 0 / 2 | 0 | 25.00% | [0.84%, 70.76%] | low (prior-dominated) |
| `/pm/punch_gill` | 0 / 1 | 0 | 33.33% | [1.26%, 84.19%] | low (prior-dominated) |

**Failure-mode split (418 precondition vs 401 not authorised):** 7 × 418 + 1 × 401 = 8.
- `/vgr/pick_up_and_transport`: 5 × 418
- `/hbw/store_empty_bucket`: 2 × 418
- `/hbw/unload`: 1 × 401

Modelling note: failures are modelled as a single Bernoulli outcome per attempt (no retry loop observed in the log; a case either continues or terminates). The 418/401 split is documentation only.

## 5. Per-variant early-exit rate

Basis: the **15 non-censored cases** (12 early exits + 3 completions). Pooled rate: **12/15 = 80.0%**, bootstrap 95% CI **[60.0%, 100%]**, Beta(1,1) 95% CI [54.4%, 92.7%]. Confidence: **medium** (n = 15 cases).

| Variant | Released | Completed | Censored | Early exits | EE rate (non-censored) | Bootstrap 95% CI | Spec `early_exit_probability` | Match | Confidence |
|---|---|---|---|---|---|---|---|---|---|
| WF_101 | 2 | 1 | 0 | 1 | 0.500 | [0.000, 1.000] | 0.5 | ✓ | **low** (n=2) |
| WF_102 | 2 | 1 | 0 | 1 | 0.500 | [0.000, 1.000] | 0.5 | ✓ | **low** (n=2) |
| WF_103 | 2 | 0 | 0 | 2 | 1.000 | [1.000, 1.000] | 1.0 | ✓ | **low** (n=2) |
| WF_104 | 2 | 0 | 1 | 1 | 1.000 | [0.000, 1.000] | 1.0 | ✓ | **low** (n=1 non-censored) |
| WF_105 | 2 | 0 | 0 | 2 | 1.000 | [1.000, 1.000] | 1.0 | ✓ | **low** (n=2) |
| WF_108 | 2 | 0 | 1 | 1 | 1.000 | [0.000, 1.000] | 1.0 | ✓ | **low** (n=1 non-censored) |
| WF_109 | 2 | 0 | 1 | 1 | 1.000 | [0.000, 1.000] | 1.0 | ✓ | **low** (n=1 non-censored) |
| WF_1106 | 2 | 1 | 0 | 1 | 0.500 | [0.000, 1.000] | 0.5 | ✓ | **low** (n=2) |
| WF_1107 | 2 | 0 | 0 | 2 | 1.000 | [1.000, 1.000] | 1.0 | ✓ | **low** (n=2) |

**Cross-check verdict:** observed per-variant early-exit rates agree with the spec's `early_exit_probability` for **all 9 variants** (0.5 observed where spec = 0.5; 1.0 observed where spec = 1.0). However, every per-variant estimate rests on **1–2 non-censored cases**, so the agreement is consistent but **not statistically confirmatory** — the CIs are degenerate or full-range. The spec values are retained as-is (they were derived in Phase 2 from the same evidence plus the workflow definitions); flag as **low confidence** for validation purposes.

## 6. Yield

- **3 / 18 = 16.7%** of released cases completed (reached `/hbw/store`).
- Bootstrap 95% CI (1000 resamples on cases): **[0.0%, 33.3%]**.
- Confidence: **low** (n = 18, 3 successes). Note the yield is dominated by the high early-exit rate (80% of non-censored cases), not by failures — only 8 of 192 instances failed.

## 7. Per-variant case counts (variant-mix sanity check)

| Variant | Released (observed) | Observed mix | Spec mix (`probability`) | Completed |
|---|---|---|---|---|
| WF_101 | 2 | 11.1% | 13.33% | 1 |
| WF_102 | 2 | 11.1% | 13.33% | 1 |
| WF_103 | 2 | 11.1% | 13.33% | 0 |
| WF_104 | 2 | 11.1% | 6.67% | 0 |
| WF_105 | 2 | 11.1% | 13.33% | 0 |
| WF_108 | 2 | 11.1% | 6.67% | 0 |
| WF_109 | 2 | 11.1% | 6.67% | 0 |
| WF_1106 | 2 | 11.1% | 13.33% | 1 |
| WF_1107 | 2 | 11.1% | 13.33% | 0 |
| **Total** | **18** | 100% | 100% | **3** |

**Sanity check:** the observed mix is a perfectly uniform 2-per-variant (11.1% each) vs the spec's two-tier mix (13.33% × 6 variants, 6.67% × 3 variants). With n = 18 the deviation is well within sampling noise (a multinomial draw of 18 from the spec mix has expected counts 2.4/1.2 per variant; the observed 2/2/2 pattern is unremarkable). **No flag raised** — the spec variant mix is retained. Confidence: **low** (n = 18), but the check passes.

## 8. Bootstrap summary & confidence flags

All CIs: 1000 resamples, seed 42, percentile method, resampling at the natural unit.

| Statistic | Point | 95% CI | Unit | Confidence |
|---|---|---|---|---|
| Overall instance failure rate | 4.17% | [1.56%, 7.29%] | 192 instances | medium |
| `/vgr/pick_up_and_transport` failure | 9.09% | [4.03%, 19.62%] (Beta) | 55 instances | medium |
| `/hbw/store_empty_bucket` failure | 13.33% | [4.05%, 38.35%] (Beta) | 15 instances | low–medium |
| `/hbw/unload` failure | 5.88% | [1.38%, 27.29%] (Beta) | 17 instances | low |
| 17 zero-failure activities | 0 (prior 6.25–33.33%) | see §4 | n = 1–14 | low (prior-dominated) |
| Pooled early-exit rate | 80.0% | [60.0%, 100%] | 15 cases | medium |
| Per-variant early-exit rates | 0.5 / 1.0 | degenerate or full-range | 1–2 cases each | **low** |
| Yield (completed / released) | 16.7% | [0.0%, 33.3%] | 18 cases | low |
| Throughput | 3.39 cases/h | — (fixed window) | 3 completions | low |
| Variant mix | uniform 2/variant | — | 18 cases | low (check passes) |

## 9. Assumptions (autonomous run — best evidence, recorded)

1. The 3 right-censored cases (WF_104_21, WF_108_18, WF_109_16) are identified by release timing (last logged event within 43 s of window end); no instance is in-progress at window end, so this is the only available censoring signal. Consistent with the Phase 2 classification.
2. The 12 interior stops are early exits (probabilistic stop at a spec-defined position), not failures or data gaps — supported by 12/12 exact matches to spec early-exit positions.
3. Failure = Bernoulli per attempt, no retry loop; the 418/401 status split is documentation only and is not modelled separately.
4. Zero-failure activities receive a Beta(1,1) posterior (never a bare 0), per plan §3.3; their posterior means are prior-dominated and must not be read as evidence of real failure risk.
5. Per-variant early-exit rates and the variant mix rest on 1–2 cases per variant; agreement with the spec is treated as consistency, not confirmation.
6. Throughput and yield are validation targets for the simulation, not fitted inputs; the simulation's own early-exit probabilities (spec `variants`) are the modelling inputs.

## 10. Risks / low-confidence flags

- **Per-variant early-exit probabilities: low confidence** (1–2 non-censored cases per variant). The spec values pass the consistency check but cannot be statistically validated from this log.
- **Yield 16.7%: low confidence** — CI includes 0; driven by early exits, not defects.
- **`/hbw/store_empty_bucket` failure rate (13.3%, n=15): low–medium** — CI spans [4%, 38%]; the single highest observed rate.
- **Zero-failure activities:** no evidence either way; Beta(1,1) priors keep the model safe but are not data.
- **Throughput (3.39 cases/h):** 3 events; any simulation comparison should use the full 3183.2 s window and expect high variance.
