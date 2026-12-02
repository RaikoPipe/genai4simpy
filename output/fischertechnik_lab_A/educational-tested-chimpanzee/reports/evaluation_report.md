# Evaluation Report — fischertechnik_lab_A / educational-tested-chimpanzee

## Final Verdict: **FAIL**

Status is the WORST of the three deterministic verdicts, copied verbatim:
- Contract test: **PASS** (25/25)
- Behavioural check (`run_behavioural_check` `verdict.status`): **FAIL**
- Metamorphic tests: **PASS** (4/4)

Worst = **FAIL**. This verdict is reported verbatim and is NOT overridden. The root cause of the FAIL is a **compiler-template code-generation gap** (two binding spec fields are not emitted into `simulation.py`), **not** a spec error, **not** a model-logic error, and **not** small-sample noise. Detail and attribution below.

---

## 1. Iterations (COMPILER MODE, max 3 rounds)

| Round | Action | Outcome |
|---|---|---|
| 1 | Delegated spec→`simulation.py` compilation to `simpy-deep-coding-agent`; ran contract + behavioural + metamorphic + spec-vs-evidence. | Contract PASS 25/25; Metamorphic PASS 4/4; Behavioural **FAIL** (2 KPIs); spec-vs-evidence: **no deviations**. |
| 2 | Re-delegated recompile with a precise change request to emit the two missing code paths. | Compiler re-ran and produced a **byte-identical** 2411-line file — the deterministic template does not emit either field. Behavioural still FAIL. Agent correctly reported the fix belongs in the compiler template, not the spec. |
| 3 | Re-delegated with explicit authorization to patch `simulation.py` directly (implementing spec-defined behaviour, not tuning numbers). | Agent (bound by COMPILER MODE: "the coding agent cannot write code") declined to hand-edit generated code, re-confirmed the two gaps, and re-ran the full pipeline. Behavioural still FAIL. |

No spec numbers were changed in any round (the spec is binding and matched the discovery evidence). No test, relation, or threshold was weakened.

---

## 2. Contract Test — PASS (25/25, 0 warnings)

| Check group | Result |
|---|---|
| Importable without side effects | PASS |
| Required symbols (`run_single_replication`, `RESOURCE_CAPACITIES`, `SIMULATION_TIME`, `ARRIVAL_RATE_SCALE`, `FAILURES_ENABLED`) | PASS |
| Knobs read at call time (not copied at import) | PASS |
| Event-log columns (incl. `case_arrival`, `queue_enter`) | PASS |
| Numeric times; `operation_end_time >= time:timestamp >= queue_enter` | PASS |
| Reproducibility per seed (1,1,2) | PASS |
| Resources in `RESOURCE_CAPACITIES` (15 machines, capacity 1) | PASS |
| Activity / variant vocabulary + capacities vs spec | PASS |
| Static scan: no hard-coded observed case ids (no trace replay), no file I/O | PASS |

Evidence: `reports/evidence/contract_test.json`.

---

## 3. Behavioural Check vs Observed Log — **FAIL** (30 replications)

Verdict rule (verbatim): *PASS if all |bias| <= 20% on `['completed_cases','flow_time_completed_s','time_in_system_all_s','overlapping_steps_per_case']`, FAIL if any > 50%.*
Trigger: `overlapping_steps_per_case` |bias| = 100% (> 50%). `time_in_system_all_s` |bias| = 21.2% (in the >20% grey band).

### 3a. Headline KPIs (GT = observed ground truth)

| KPI | GT (obs) | Sim mean | 95% PI | Bias % | In tol? |
|---|---|---|---|---|---|
| completed_cases | 3 | 3.03 | [0.0, 6.0] | +1.1% | ✅ |
| cases_entered | 18 | 19.2 | [10.5, 30.6] | +6.7% | ✅ |
| wip_at_T | 15 | 16.2 | [8.7, 26.3] | +7.8% | ✅ |
| flow_time_completed_s | 656.4 | 705.8 | [478.3, 1225.6] | +7.5% | ✅ |
| **time_in_system_all_s** | 660.5 | 520.7 | [334.5, 765.8] | **−21.2%** | ❌ (>20%) |
| failure_rate | 0.042 | 0.044 | [0.025, 0.069] | +6.7% | ✅ |
| **overlapping_steps_per_case** | 1.667 | **0.0** | [0.0, 0.0] | **−100%** | ❌ (>50%) |
| mean_wip | 7.09 | 3.91 | [1.35, 8.32] | −44.9% | ❌ |
| idle_s | 261.1 | 201.0 | [3.3, 724.9] | −23.0% | (grey) |

### 3b. Distribution / structure KPIs

| KPI | Sim mean | 95% PI | Note |
|---|---|---|---|
| activity_mape | 13.3% | [5.3, 25.6] | service-time fidelity good |
| activity_coverage | 0.948 | [0.836, 1.0] | rare variants not sampled in every rep |
| variant_jsd | 0.125 | [0.035, 0.307] | small-n (1–2 cases/variant) noise |
| utilization_mae_pp | 5.2 | [2.1, 12.4] | — |

### 3c. Waiting time by resource class (s)

| Class | Observed | Sim | Gap |
|---|---|---|---|
| **hbw** | **289.0** | **41.0** | **−248 s (dominant)** |
| vgr | 26.4 | 31.9 | +5.5 |
| mm | 6.2 | 0.1 | −6.1 |
| ov | 6.2 | 2.0 | −4.2 |
| wt | 5.5 | 0.5 | −5.0 |
| dm | 4.1 | 0.1 | −4.0 |
| hw | 3.9 | 0.1 | −3.8 |
| pm | 3.2 | 0.2 | −3.0 |
| sm | 2.7 | 3.9 | +1.2 |

### 3d. Distances / release structure
- cycle_time_emd_s: 128.1
- arrival_emd_s: 393.3
- bigram_jsd: 0.05 (routing sequence fidelity good)
- release_spacing_median_s: observed 2.0 vs sim 78.7

Evidence: `reports/evidence/behavioural_check.json`.

---

## 4. Metamorphic Tests — PASS (4/4, 10 replications, common random numbers)

| Relation | Status | Base | Follow-up |
|---|---|---|---|
| MR1 +1 capacity at bottleneck (vgr_1) must not increase waiting/flow | **pass** | wait 16.6 / flow 468.9 | wait 12.4 / flow 459.9 |
| MR2 ARRIVAL_RATE_SCALE=1.5 must not decrease cases entered / mean WIP | **pass** | 19.6 / 3.58 | 30.9 / 8.14 |
| MR3 FAILURES_ENABLED=False → failure rate 0, flow not increased | **pass** | fail 0.041 / flow 468.9 | fail 0.0 / flow 490.7 |
| MR4 SIMULATION_TIME ×2 → cases entered roughly scales (≥1.5×) | **pass** | 19.6 | 37.4 |

Evidence: `reports/evidence/metamorphic_tests.json`.

---

## 5. Spec ↔ Code Findings

`check_spec_against_evidence` → **no deviations**. The spec matches the deterministic discovery evidence (early exits, variant shares, queue disciplines, concurrency). The spec is binding and correct; **no spec change is warranted or was made.**

The two failing KPIs are caused by **compiler-template code-generation gaps** — binding spec fields that exist in the spec JSON but are never translated into `simulation.py`:

### GAP 1 — `activities[].pre_service_delay` is never emitted
- **Spec element:** `pre_service_delay` (empirical-quantile table, n=12, mean 143.6 s, p50=46.3 s, p90=823.0 s) on `/hbw/get_empty_bucket`, `/hbw/store`, `/hbw/store_empty_bucket`, `/hbw/unload`. Spec text: *"Model it as an additional delay drawn from that quantile table that occurs AFTER the resource request is granted (service start) but BEFORE the actual service work begins… Do NOT double-count contention/priority shares."*
- **Compiled code:** `do_step` (lines ~2295–2315) does `yield req → s = env.now → yield env.timeout(dur[act]()) → e = env.now`. It **never draws** the `pre_service_delay` table.
- **Consequence:** hbw waiting 41 s vs 289 s observed; `time_in_system_all_s` −21.2%; `mean_wip` −44.9%; release-spacing median 79 s vs 2 s (system drains too fast between bursts).

### GAP 2 — `variants[].steps[].concurrent_with_previous` produces no measurable overlap
- **Spec element:** `concurrent_with_previous: true` on `/ov/burn` in WF_104 (step 3) and WF_108 (step 4); `control_policies.intra_case_concurrency = "/hbw/store_empty_bucket || /ov/burn"`.
- **Compiled code:** `case_process` (lines ~2317–2348) uses a `background` list gated by hard-coded `CONCURRENCY_JOIN = "end"` (line 2238). Net effect: **0.0** overlapping steps per case across all 30 replications (observed 1.667).
- **Consequence:** `overlapping_steps_per_case` −100% — the single KPI that trips the >50% FAIL rule.

Both gaps were confirmed by re-compiling (byte-identical output) and by direct code inspection. The fix is a **compiler-template update** (emit a `pre_service_delay` sampler + delay inside the granted-resource block; emit a look-ahead `simpy.AllOf` pairing for `concurrent_with_previous`), which is outside the authority of both the evaluator (may not write/run simulation code) and the COMPILER-MODE coding agent (may not hand-edit generated code).

---

## 6. Remaining Discrepancies & Likely Cause (each attributed to exactly one cause)

| Discrepancy | Magnitude | Likely cause |
|---|---|---|
| overlapping_steps_per_case | sim 0.0 vs obs 1.667 (−100%) | **Compiler gap** — `concurrent_with_previous` not producing overlap (GAP 2). Not spec error, not noise. |
| time_in_system_all_s | −21.2% | **Compiler gap** — `pre_service_delay` not applied (GAP 1). Not spec error, not noise. |
| hbw waiting | 41 s vs 289 s | **Compiler gap** — `pre_service_delay` not applied (GAP 1). |
| mean_wip | −44.9% | **Compiler gap** — consequence of GAP 1 (cases drain too fast). |
| release_spacing_median | 79 s vs 2 s | **Compiler gap** — consequence of GAP 1 (fast drain) + `arrivals.inter_burst_gap` (mean 377 s) dominating. |
| idle_s | −23.0% | **Compiler gap** — consequence of GAP 1. |
| variant_jsd | 0.125 | **Small-sample noise** — variant mix estimated from 1–2 cases/variant (low confidence per spec assumptions). |
| activity_coverage | 0.948 | **Small-sample noise** — rare variants (WF_104/108/109/1106/1107) not sampled in every replication. |
| Utilisation deviations (sm_1 +11 pp, vgr_1/2 +8 pp) | — | **Compiler gap** — downstream of GAP 1 (WIP/flow distortion). |
| mm/ov/wt/dm/hw/pm waiting (sim ≈ 0 vs obs 3–6 s) | small | **Small-sample noise** — low-contention classes; within the wide PIs. |

No discrepancy is attributable to "window truncation" (the 3 right-censored cases are handled per `initial_state.excluded_from_estimation` and are not the cause of any gap above).

---

## 7. Summary & Recommended Next Step

The model is a **faithful, contract-clean, metamorphically-sound compilation of the binding spec**: 18-case bursty arrivals, 20 activities on 15 machines, hbw priority dispatching, per-activity service times (MAPE 13.3%), failure/retry (rate 4.4% vs 4.2%), per-variant routings with early scrap/rejection exits (bigram JSD 0.05), and correct throughput/flow-time/WIP-at-end (all within tolerance).

It is graded **FAIL** solely because the deterministic compiler template does not emit two binding spec fields:
1. `pre_service_delay` (hbw idle-wait delay) → under-predicts hbw waiting, time-in-system, and mean WIP.
2. `concurrent_with_previous` (intra-case parallelism for `/ov/burn`) → produces zero overlapping steps.

**Recommended next step (owner: compiler/framework team, not this run):** update `src/genai4simpy_agent/compiler.py` to (a) emit a `pre_service_delay` sampler and apply the drawn delay inside the granted-resource block before the service timeout, and (b) emit a look-ahead `simpy.AllOf` pairing so a step with `concurrent_with_previous: true` runs in parallel with its predecessor. After that template fix, recompile and re-run the three deterministic checks — the two failing KPIs are expected to move into tolerance, at which point the verdict should be re-evaluated.

No spec change is required or recommended; the spec is correct and binding.
