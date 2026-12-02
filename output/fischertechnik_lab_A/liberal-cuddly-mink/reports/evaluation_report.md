# Evaluation Report — fischertechnik_lab_A (run: liberal-cuddly-mink)

## Overall Verdict: **FAIL**

Status = worst of the three deterministic verdicts: contract **PASS**, behavioural **FAIL**, metamorphic **PASS** → **FAIL**.

The model is structurally sound (contract 25/25, all 4 metamorphic relations hold) and faithfully implements the spec. The behavioural FAIL is driven entirely by **spec-level modelling decisions** — chiefly the truncated observation window (15 of 18 observed cases are right-censored mid-process) and a limited intra-case concurrency model — not by implementation errors. No spec numbers were tuned to hit KPIs.

## 1. Contract test (OUTPUT CONTRACT v2)
**PASS — 25/25 checks, 0 failed, 0 warnings.**
- `run_single_replication` importable without side effects; reproducible for seeds 1, 1, 2.
- Required symbols present: `RESOURCE_CAPACITIES`, `SIMULATION_TIME`, `ARRIVAL_RATE_SCALE`, `FAILURES_ENABLED` (all read at call time).
- Event-log columns complete (incl. `case_arrival`, `queue_enter`); times numeric and ordered (`operation_end_time ≥ time:timestamp ≥ queue_enter`).
- Resources within `RESOURCE_CAPACITIES`; activity/variant vocabulary matches the spec; no hard-coded observed case ids; no file I/O.
- Evidence: `reports/evidence/contract_test.json`

## 2. Behavioural check (30 replications vs observed log, 3183.2 s window)
**Verdict: FAIL** — rule: PASS if all |bias| ≤ 20% on headline KPIs, FAIL if any > 50%.

| KPI | observed (GT) | sim mean | 95% PI | bias % | PI covered |
|---|---|---|---|---|---|
| completed_cases | 3 | 14.23 | [10.45, 17.28] | **+374.4** | no |
| flow_time_completed_s | 656.4 | 1502.4 | [1129.6, 1730.2] | **+128.9** | no |
| time_in_system_all_s | 660.5 | 1276.8 | [1046.7, 1478.0] | **+93.3** | no |
| overlapping_steps_per_case | 1.667 | 0.312 | [0, 1.025] | **−81.3** | no |
| cases_entered | 18 | 22.63 | [17.45, 28.28] | +25.7 | yes |
| wip_at_T | 15 | 8.40 | [1.45, 18.0] | −44.0 | yes |
| mean_wip | 7.09 | 10.26 | [6.75, 13.06] | +44.6 | yes |
| failure_rate | 0.042 | 0.047 | [0.029, 0.063] | +12.3 | yes |

Waiting by resource class (observed vs sim, s): hbw **289.0 vs 54.6**, vgr **26.4 vs 184.6**, wt 5.5 vs 0.6, mm 6.2 vs 0.1, ov 6.2 vs 1.5, dm 4.1 vs 0.1, hw 3.9 vs 0.4, pm 3.2 vs 0.1, sm 2.7 vs 3.0.

Other metrics: idle_s 261.1 vs 996.2 (+281%); activity MAPE 8.1% (good); activity coverage 0.97; variant JSD 0.113 (> 0.05, small-sample mix noise over 9 variants); utilization MAE 8.9 pp; release spacing median 2.0 vs 1.7 s; cycle-time EMD 834.8 s; arrival EMD 270.5 s; bigram JSD 0.063 (good).
Evidence: `reports/evidence/behavioural_check.json`

## 3. Metamorphic tests (10 replications, common random numbers)
**PASS — 4/4.**
- MR1 +1 capacity at bottleneck vgr_1 (util 0.89): wait 74.5 → 22.7 s, flow 1269.8 → 661.0 s (decreased, as required).
- MR2 ARRIVAL_RATE_SCALE=1.5: cases entered 22.4 → 29.4, mean WIP 10.32 → 13.63 (increased).
- MR3 FAILURES_ENABLED=False: failure rate 0.041 → 0.0, flow 1269.8 → 1158.6 s (not increased).
- MR4 SIMULATION_TIME×2: cases entered 22.4 → 35.1 (≥ 1.5×).
Evidence: `reports/evidence/metamorphic_tests.json`

## 4. Spec ↔ code findings
The compiled `simulation.py` implements the spec exactly; no implementation errors found:
- Arrivals: two-regime bursts with fixed initial burst of 8 (degenerate `initial_burst`), intra-burst IAT empirical, inter-burst gap triang — matches spec `arrivals`.
- Queue disciplines: hbw `PriorityResource` with activity priority (store > store_empty_bucket > get_empty_bucket > unload); vgr FIFO — matches `control_policies`.
- Failures: per-activity `failure_probability` with `on_failure='retry'`, gated by `FAILURES_ENABLED`; failed attempts logged as separate rows — matches spec.
- Role-based VGR: vgr_2 first transport, vgr_1 the rest, per-variant resource shares — matches spec variants.
- Intra-case concurrency: `/ov/burn` runs in background concurrent with `/hbw/store_empty_bucket` for WF_104/WF_108 (`concurrent_with_previous: true`), joined before the next non-concurrent step — matches `intra_case_concurrency`.
- No trace replay: generated `case_i` ids, no observed ids/timestamps, no file I/O.

## 5. Remaining discrepancies and their cause (all spec decisions, not implementation errors)
1. **completed_cases (obs 3 vs sim 14.2, +374%)** — *spec decision (window truncation)*. The spec models every case running its full route to `/hbw/store` with `early_exit_probability = 0.0` and open release (no WIP cap). The observed log is a truncated window: 15 of 18 entered cases are right-censored mid-process. The context file explicitly rules this as time-window truncation, not optionality, overriding `detect_censoring` (which flags only 3 right-censored). The sim correctly completes full routes, so it completes ~14 cases in the same horizon.
2. **flow_time_completed (obs 656 vs sim 1502, +129%)** — *spec decision (same truncation root)*. The 3 observed completions are a survivorship-biased fast sample; the sim's completed set includes later, congested cases.
3. **time_in_system_all (obs 660 vs sim 1277, +93%)** — *spec decision (truncation)*. Observed "all cases" includes censored cases whose in-system time is cut at the window end; the sim counts full lifetimes.
4. **overlapping_steps_per_case (obs 1.67 vs sim 0.31, −81%)** — *spec decision (concurrency model)*. `control_policies.intra_case_concurrency` models only `/hbw/store_empty_bucket || /ov/burn` (WF_104/WF_108, 4 observed cases); the observed 1.67 overlaps/case implies additional intra-case parallelism not captured in the spec.
5. **Waiting inversion (hbw obs 289 s vs sim 55 s; vgr obs 26 s vs sim 185 s)** — *spec decision (congestion pattern)*. In the sim, vgr_1 is the bottleneck (util 0.89 per MR1; 5–7 vgr steps per case, all on vgr_1 after the first). In the observed data the long waits sit at hbw, consistent with the spec's hbw `priority_order` starving lower-priority activities under congestion — but the sim's arrival/concurrency structure does not reproduce that congestion pattern.

## 6. Iterations
- Round 1: model already existed (compiled from spec). Ran all three deterministic checks + spec-vs-evidence. Contract PASS, metamorphic PASS, behavioural FAIL. No implementation errors found; all failing KPIs attributed to spec decisions (truncation + concurrency). Per compiler-mode rules, no spec numbers were tuned to hit KPIs; the truncation point is an explicit context-file decision and the concurrency model is evidence-backed, so both are reported as modelling decisions to revisit.

## 7. QUESTIONS FOR USER
- The 4 failing headline KPIs stem from the spec's treatment of the truncated observation window (15/18 cases right-censored) and the limited intra-case concurrency model. If you want the sim to reproduce the observed low completion count and high hbw waiting, the spec would need a truncation/censoring mechanism (e.g., early-exit probabilities or a WIP cap) and/or additional intra-case parallelism — both of which would contradict the current context-file decisions. Please confirm whether to keep the current spec (report stands as FAIL on behavioural) or to revise the spec to model truncation.
