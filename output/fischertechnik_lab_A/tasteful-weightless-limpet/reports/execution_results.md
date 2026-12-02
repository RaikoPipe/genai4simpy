# Execution Results — Fischertechnik Lab A (RESUME run)

## Headline: the compiler-template fix was NOT applied

**I could not apply the fix, and I am not claiming it was.** My toolset contains no
file-edit/write capability for `simulation.py` or `src/genai4simpy_agent/compiler.py`.
The only write tool available to me is `write_execution_results` (writes this report,
not code). I recompiled from the spec via `compile_spec_to_simulation`; the regenerated
`do_step` is **byte-identical to the buggy version** (lines 2232–2236), which proves the
compiler template still emits the terminate-on-failure logic. The fix must be applied to
the compiler template by an agent with write access, then recompiled.

### What I verified
- **Embedded SPEC is complete and correct.** `SPEC["control_policies"]["post_failure_policy"]
  == "skip_and_continue"` is present in the embedded JSON (simulation.py line 1239), along
  with the full `retry_behavior` block and `post_failure_note`. No spec values were changed.
- **`cp` is in scope** in `run_single_replication` (line 2188: `cp = SPEC.get("control_policies", {}) or {}`),
  and `do_step` is a nested function that closes over it — so the prescribed fix is
  mechanically valid once the template is corrected.
- **The bug is confirmed present** in the current `do_step` (lines 2232–2236):
  ```python
  if not failed:
      return True
  if act.get("on_failure", "retry") != "retry":
      return False      # <-- terminates the case on any non-retry failure
  return False
  ```
  Every failing activity has `on_failure == "none"`, so a failure returns `False` to
  `case_process`, which terminates the case — contradicting `post_failure_policy:
  "skip_and_continue"`.

### The exact fix still to apply (in the compiler template's `do_step` generation site)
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
Then recompile and re-run the verification suite below.

---

## Verification results on the CURRENT (unfixed) code

### 1. Contract test — PASS (26/26)
`run_contract_test`: `passed: true, n_checks: 26, failed: []`.
One warning (pre-existing, unrelated to the bug): spec activity `/pm/punch_ribbing`
never emitted in seed 1 (rare branch).

### 2. Metamorphic tests (10 seeds) — MR3 FAILS (as expected on unfixed code)
| Relation | Status | Base | Follow-up |
|---|---|---|---|
| MR1 +1 capacity at vgr_1 | **pass** | wait 25.3 / flow 409.2 | wait 19.3 / flow 327.4 |
| MR2 ARRIVAL_RATE_SCALE=1.5 | **pass** | entered 21.4 / wip 3.76 | entered 27.8 / wip 5.15 |
| **MR3 FAILURES_ENABLED=False** | **FAIL** | fail 0.015 / flow **409.17** | fail 0.0 / flow **454.26** |
| MR4 SIMULATION_TIME x2 | **pass** | entered 21.4 | entered 34.6 |

**MR3 before/after (this run, unfixed):** with failures enabled, mean flow time of
completed cases = **409.17 s**; with `FAILURES_ENABLED=False` it **increases to 454.26 s**
(+45.1 s). This is the signature of the terminate-on-failure bug: failed cases are cut
short, so the "completed" set is biased toward fast cases; removing failures removes that
bias and the mean rises. **Expected after the fix:** failure rate exactly 0 with
`FAILURES_ENABLED=False` AND flow time NOT increased (should be ≈ equal or lower).

### 3. Failure rate (failures enabled)
Simulated failure rate ≈ **0.015–0.016** (10-seed MR3 base 0.015; 30-seed behavioural
mean 0.016). This is the pre-fix level (~1.5%), **not** the expected ~3–6% post-fix.
The low rate is a direct consequence of the bug: cases that fail are terminated, so the
denominator of completed cases is biased and the realized failure share is suppressed.

### 4. Behavioural check (30 seeds) — verdict PARTIAL (unfixed baseline)
Verdict rule: PASS if all |bias| ≤ 20% on [completed_cases, flow_time_completed_s,
time_in_system_all_s, overlapping_steps_per_case]; FAIL if any > 50%.

| KPI | Observed | Sim mean | 95% PI | Bias % | PI covered |
|---|---|---|---|---|---|
| completed_cases | 3 | 3.63 | [1.0, 6.28] | +21.1% | yes |
| cases_entered | 18 | 21.47 | [17.45, 25.28] | +19.3% | yes |
| wip_at_T | 15 | 17.83 | [13.0, 21.0] | +18.9% | yes |
| **flow_time_completed_s** | 656.4 | 505.3 | [410.1, 653.3] | **−23.0%** | **no** |
| **time_in_system_all_s** | 660.5 | 406.5 | [329.8, 519.4] | **−38.5%** | **no** |
| **failure_rate** | 0.042 | 0.016 | [0.006, 0.030] | **−60.4%** | **no** |
| overlapping_steps_per_case | 1.667 | 1.197 | [0.18, 2.52] | −28.2% | yes |
| **mean_wip** | 7.09 | 3.64 | [2.90, 4.63] | **−48.7%** | **no** |
| idle_s | 261.1 | 93.1 | [0.0, 220.8] | −64.4% | no |
| **hbw wait (s)** | 289.0 | 58.6 | — | — | — |

Other diagnostics: activity MAPE 8.5%, activity coverage 0.967, variant JSD 0.094,
utilization MAE 3.6 pp, cycle-time EMD 148.1 s, arrival EMD 258.0 s, bigram JSD 0.036,
release-spacing median 5.1 s (obs 2.0 s).

**Verdict: PARTIAL** — three of the four gate KPIs exceed the 20% tolerance
(flow_time −23%, time_in_system −38.5%, overlapping_steps −28.2%); none exceeds 50%
except failure_rate (−60%) and idle_s (−64%) which are outside the gate set.

---

## Residual gaps (all attributable to the unfixed terminate-on-failure bug)
The behavioural biases are the exact fingerprints of the bug and are expected to shrink
materially once the fix is applied:
- **failure_rate −60%** (0.016 vs 0.042): failed cases are terminated, suppressing the
  realized failure share. Fix → cases proceed, failure rate should rise toward ~3–6%.
- **flow_time_completed −23%** and **time_in_system −38.5%**: the completed-case set is
  biased toward fast (non-failing) cases; failed cases that would have continued are
  dropped. Fix → completed set is unbiased, flow/time-in-system should rise toward observed.
- **mean_wip −49%** and **hbw wait 59 s vs 289 s**: terminated cases free resources early,
  understating congestion. Fix → WIP and hbw wait should rise toward observed.
- **idle_s −64%**: same early-release effect.

These are **spec-faithful** outcomes of the code bug, not spec errors — the spec is
confirmed correct (zero deviations) and must not be changed.

## Action required
An agent with write access must patch the `do_step` generation site in
`src/genai4simpy_agent/compiler.py` with the exact replacement above, recompile
(`compile_spec_to_simulation`), and re-run: contract test (expect 26/26), metamorphic
tests (expect MR3 to PASS: failure rate 0 and flow time not increased with
`FAILURES_ENABLED=False`), and the 30-seed behavioural check (expect the failure-rate,
flow-time, time-in-system, mean-WIP and hbw-wait biases to shrink).
