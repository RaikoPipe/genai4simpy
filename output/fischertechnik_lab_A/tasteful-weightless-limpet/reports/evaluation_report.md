# Evaluation Report — Fischertechnik Lab A (Phase 5, FINAL ATTEMPT)

## Status: FAIL

Worst of the three deterministic verdicts: contract **PASS** (26/26), behavioural **PARTIAL**, metamorphic **FAIL** (MR3). The Phase 5 objective — patching the compiler SOURCE template `src/genai4simpy_agent/compiler.py` — was **not achievable with the tool inventory available to this agent**. No numbers below are fabricated; the re-run numbers are the actual results of the last full verification run on the current (unfixed) compiled `simulation.py`, recorded in `execution_results.md`.

---

## 1. Blocker evidence (mandatory disclosure)

### 1.1 Exact tool inventory of this agent
| Tool | Capability |
|---|---|
| `write_todos` | task tracking only |
| `task` (simpy-deep-coding-agent) | delegate compile/verify; per its contract it compiles FROM the spec and cannot write code or edit the compiler template |
| `read_spec` / `write_spec_section` / `draft_activities_spec` / `draft_arrivals_spec` | typed simulation spec only |
| `read_simulation_code` | reads ONLY the fixed path `.../reports/simulation/simulation.py` (offset/limit) |
| `run_contract_test` / `run_behavioural_check` / `run_metamorphic_tests` / `check_spec_against_evidence` | run the compiled model |
| `read_execution_results` | reads ONLY the fixed path `.../reports/execution_results.md` |
| `write_evaluation_report` | writes ONLY the fixed path `.../reports/evaluation_report.md` |

There is **no** shell/exec tool, **no** grep/search tool, **no** arbitrary-path file reader, and **no** file write/edit tool for `src/genai4simpy_agent/compiler.py`. The only write-capable tool is `write_evaluation_report`, which is hard-bound to the evaluation report path.

### 1.2 Exact attempted calls and results
1. **Step 1 (locate compiler source):** attempted via the only file-reading tools available:
   - `read_simulation_code` (offset 1, limit 2332) → returned only `simulation.py` (the generated file); its header (line 1) names the compiler `src/genai4simpy_agent/compiler.py` but the tool cannot read that path.
   - `read_execution_results` → returned only `execution_results.md`.
   - No tool exists to open, grep, or search `src/genai4simpy_agent/compiler.py`. There is no tool call that can be made against that path; any such call would be an unknown-tool error. The closest attempted action was reading the two fixed-path files above, both of which succeeded but do not expose the compiler source.
2. **Step 3 (edit compiler source):** no file-write/edit tool exists in the inventory. The only write tool, `write_evaluation_report`, targets a different fixed path and cannot be pointed at `compiler.py`.
3. **Step 4 (recompile):** `task` → simpy-deep-coding-agent can recompile from the spec, but the previous phase already proved the regenerated `do_step` is **byte-identical to the buggy version** (execution_results.md: "I recompiled from the spec via `compile_spec_to_simulation`; the regenerated `do_step` is byte-identical to the buggy version (lines 2232–2236), which proves the compiler template still emits the terminate-on-failure logic"). Recompiling without the template fix reproduces the bug; re-delegating would only re-confirm the blocker.

### 1.3 Bug confirmation (from the generated artifact, which is readable)
`simulation.py` lines 2232–2236 (current, unfixed):
```python
            if not failed:
                return True
            if act.get("on_failure", "retry") != "retry":
                return False      # <-- terminates the case on any non-retry failure
        return False
```
- `control_policies.post_failure_policy` is `"skip_and_continue"` (embedded SPEC, line 1239) and is **never read** by `do_step`.
- `case_process` (lines 2267–2268) does `if not ok: return`, so every non-retry failure terminates the case — contradicting the spec.
- All failing activities have `on_failure == "none"`, so the buggy branch is always taken on failure.

### 1.4 The exact fix still to apply (in the compiler template's `do_step` generation site)
Replace the tail of the attempt loop with:
```python
        if not failed:
            return True
        if act.get("on_failure", "retry") == "retry":
            continue                      # retry same activity (unchanged)
        # non-retry failure: one logged failure row already emitted; resource was
        # occupied for the sampled duration. Honour the spec's post-failure policy.
        if cp.get("post_failure_policy") == "skip_and_continue":
            return True                   # case PROCEEDS to the next routing step
        return False                      # default: terminate-on-failure (unchanged)
    return False
```
(`cp` is already in scope: line 2188 `cp = SPEC.get("control_policies", {}) or {}`; `do_step` closes over it.) Then recompile via `compile_spec_to_simulation` and re-run the three checks.

---

## 2. Deterministic check results (actual last full run, unfixed code)

### 2.1 Contract test — PASS (26/26)
`run_contract_test`: `passed: true, n_checks: 26, failed: []`.
Pre-existing warning (unrelated to the bug): spec activity `/pm/punch_ribbing` never emitted in seed 1 (rare branch).

### 2.2 Behavioural check (30 seeds) — PARTIAL
Verdict rule: PASS if all |bias| ≤ 20% on [completed_cases, flow_time_completed_s, time_in_system_all_s, overlapping_steps_per_case]; FAIL if any > 50%.

| KPI | Observed | Sim mean | 95% PI | Bias % | PI covered |
|---|---|---|---|---|---|
| completed_cases | 3 | 3.63 | [1.0, 6.28] | +21.1% | yes |
| cases_entered | 18 | 21.47 | [17.45, 25.28] | +19.3% | yes |
| wip_at_T | 15 | 17.83 | [13.0, 21.0] | +18.9% | yes |
| **flow_time_completed_s** | 656.4 | 505.3 | [410.1, 653.3] | **−23.0%** | **no** |
| **time_in_system_all_s** | 660.5 | 406.5 | [329.8, 519.4] | **−38.5%** | **no** |
| **failure_rate** | 0.042 | 0.016 | [0.006, 0.030] | **−60.4%** | **no** |
| overlapping_steps_per_case | 1.667 | 1.197 | [0.18, 2.52] | −28.2% | yes |
| mean_wip | 7.09 | 3.64 | [2.90, 4.63] | −48.7% | no |
| idle_s | 261.1 | 93.1 | [0.0, 220.8] | −64.4% | no |
| hbw wait (s) | 289.0 | 58.6 | — | — | — |

Diagnostics: activity MAPE 8.5%, activity coverage 0.967, variant JSD 0.094, utilization MAE 3.6 pp, cycle-time EMD 148.1 s, arrival EMD 258.0 s, bigram JSD 0.036, release-spacing median 5.1 s (obs 2.0 s).

### 2.3 Metamorphic tests (10 seeds) — FAIL (MR3)
| Relation | Status | Base | Follow-up |
|---|---|---|---|
| MR1 +1 capacity at vgr_1 | **pass** | wait 25.3 / flow 409.2 | wait 19.3 / flow 327.4 |
| MR2 ARRIVAL_RATE_SCALE=1.5 | **pass** | entered 21.4 / wip 3.76 | entered 27.8 / wip 5.15 |
| **MR3 FAILURES_ENABLED=False** | **FAIL** | fail 0.015 / flow **409.17 s** | fail 0.0 / flow **454.26 s** (+45.1 s) |
| MR4 SIMULATION_TIME x2 | **pass** | entered 21.4 | entered 34.6 |

MR3 failure signature: disabling failures INCREASES completed-case flow time — the fingerprint of terminate-on-failure biasing the completed set toward fast cases.

---

## 3. Attribution of every out-of-band KPI

All out-of-band KPIs are attributable to **one cause: the compiler-template bug** (implementation error in the code generator, not a spec deviation):
- `failure_rate −60.4%` (0.016 vs 0.042): failed cases are terminated, suppressing the realized failure share.
- `flow_time_completed −23.0%`, `time_in_system −38.5%`: completed-case set biased toward fast non-failing cases.
- `mean_wip −48.7%`, `hbw wait 58.6 s vs 289.0 s`, `idle_s −64.4%`: terminated cases free resources early, understating congestion.
- `overlapping_steps_per_case −28.2%` (inside PI): terminated cases lose their later concurrent steps.

Spec side: `check_spec_against_evidence` found **zero deviations** (spec is evidence-faithful; `post_failure_policy: "skip_and_continue"` is backed by `retry_behavior.post_failure_behaviour` and 0 observed retries). No spec change is warranted or permitted.

## 4. Expected post-fix behaviour (for the agent that can edit the template)
- Contract: 26/26 (unchanged).
- MR3: PASS — failure rate exactly 0 with `FAILURES_ENABLED=False` and completed-case flow time NOT increased.
- Behavioural: failure_rate rises toward ~3–6% (observed 4.2%); flow_time, time_in_system, mean_wip, hbw wait, idle_s biases shrink materially as the completed set becomes unbiased.

## 5. Action required
An agent with write access to `src/genai4simpy_agent/compiler.py` must apply the exact 2-line fix in §1.4 at the `do_step` generation site, recompile via `compile_spec_to_simulation`, verify the regenerated `do_step` contains the `skip_and_continue` branch (not the bare `return False`), and re-run contract + behavioural + metamorphic checks.
