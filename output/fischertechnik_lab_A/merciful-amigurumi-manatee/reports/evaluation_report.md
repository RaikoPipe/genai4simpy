# Evaluation Report — fischertechnik_lab_A / merciful-amigurumi-manatee

## Status: BLOCKED — required compiler patch CANNOT be applied (no write access to compiler.py or simulation.py)

## Phase 5 outcome: patch NOT applied (honest report, no fabrication)

The confirmed one-line fix (compiler `do_step` non-retry branch: `return False` →
`return True`) is a **compiler source** change. It cannot be applied by the evaluator
agent or by the coding agent, because **neither has a tool that writes to
`src/genai4simpy_agent/compiler.py` or to `simulation.py`.**

### Write-access test (Step 1) — result: NEITHER target is writable
- **Target (a) `src/genai4simpy_agent/compiler.py`** — NOT writable. No tool in the
  evaluator toolset targets this path. The only write tools are
  `write_evaluation_report` (hardcoded to `reports/evaluation_report.md`) and
  `write_spec_section` / `draft_activities_spec` / `draft_arrivals_spec` (hardcoded to
  the spec JSON sections). There is no general `write_file` / `edit_file` / `patch`
  tool, and no `write_compiler` tool.
- **Target (b) `simulation.py` (line 2173)** — NOT writable. `read_simulation_code` is
  **read-only** (offset/limit only, no write parameter). There is no
  `write_simulation_code` / `edit_simulation_code` tool.
- **Coding agent (`task` → simpy-deep-coding-agent)** — also cannot patch: its toolset
  is `compile_spec_to_simulation` + `write_execution_results`. `compile_spec_to_simulation`
  compiles FROM THE SPEC; the spec is correct, so recompiling reproduces the bug verbatim
  (confirmed in the prior execution results). It has no file-write/patch tool.

**Exact "error":** no available tool in the evaluator toolset can write to either
`compiler.py` or `simulation.py`. The write capability is restricted to
`reports/evaluation_report.md` and the spec JSON. This is the anticipated
"write access restricted to reports/ only" STOP condition. **No patch was fabricated.**

### Why no spec change can substitute
The defect is in the compiler's code generation, not in the spec. The spec is correct
and is the single source of truth. Recompiling from the correct spec reproduces the bug.
Changing `on_failure` is forbidden by the task and would not fix it: with
`on_failure: "retry"` the code loops `MAX_ATTEMPTS` times and still `return False`
(line 2174), aborting the case — and retries are not observed in the data. No spec edit
can alter the hardcoded `return False` in the `do_step` template.

## Current-state verification (freshly run this phase, on the unpatched build)

### Contract test — PASS (26/26 checks)
Importable without side effects; reproducible per seed (1,1,2); all required columns
incl. `case_arrival`, `queue_enter`; numeric times; `operation_end_time >=
time:timestamp >= queue_enter`; resources ⊆ `RESOURCE_CAPACITIES`; activity/variant
vocabulary matches spec; no hard-coded observed case ids; no file I/O; knobs
(`SIMULATION_TIME`, `ARRIVAL_RATE_SCALE`, `FAILURES_ENABLED`) read at call time.
Warnings only: `/pm/punch_recesses`, `/pm/punch_ribbing` not emitted in seed 1 (rare branches).

### Behavioural check (30 replications vs observed log) — FAIL
| KPI | sim mean | observed | bias |
|---|---|---|---|
| completed_cases | 0.567 | 3 | **−81.1%** |
| cases_entered | 21.83 | 18 | +21.3% |
| wip_at_T | 21.27 | 15 | +41.8% |
| flow_time_completed_s | 453.9 | 656.4 | −30.9% |
| time_in_system_all_s | 220.6 | 660.5 | **−66.6%** |
| failure_rate | 0.120 | 0.0417 | **+187.3%** |
| overlapping_steps_per_case | 1.893 | 1.667 | +13.6% |
| mean_wip | 2.268 | 7.09 | **−68.0%** |
| idle_s | 45.1 | 261.1 | −82.7% |
| activity duration MAPE | 28.1% | — | (worst /sm/sort 34%) |
| variant JSD | 0.114 | — | > 0.05 |
| hbw mean waiting | 55.8 s | 289 s | — |

Interpretation: 21.8 cases enter but only 0.57 complete and WIP at T is 21.3 — nearly
every case is aborted mid-routing by the failure-terminates-case bug. The inflated
failure rate (+187%) is a symptom: aborted cases stop generating later (mostly
successful) steps, so the attempt mix skews toward the high-failure-probability early steps.

### Metamorphic tests (10 replications) — 2 FAIL
- **MR1 FAIL**: +1 capacity at hbw_2 → wait 18.0→11.9 s (good) but flow 221.9→277.2 s (increased).
- **MR2 PASS**: ARRIVAL_RATE_SCALE=1.5 → cases 22.9→33.6, WIP 2.43→4.36.
- **MR3 FAIL**: FAILURES_ENABLED=False → failure rate 0.123→0.0 (good) but flow 221.9→397.9 s
  (increased — disabling failures should only let more cases run to completion).
- **MR4 PASS**: SIMULATION_TIME×2 → cases 22.9→43.8.

MR1/MR3 failures are consistent with the broken case lifecycle (cases dying on failure
distort flow-time comparisons), not with the arrival or resource wiring.

## Required fix (compiler change request — spec is correct as-is)
In the compiler's `do_step`/`case_process` generation:
1. `do_step` must return "attempt executed, case continues" for BOTH outcomes (e.g. always
   `return True` after logging, or a status the caller interprets as continue). Keep exactly
   one log row per attempt with the correct `lifecycle:state`.
2. `case_process` must NOT `return` on a failed attempt; it must proceed to the next step of
   the variant routing (failed step skipped). No retry loop for `on_failure: "none"`.
3. Case termination only via: (a) existing early-exit logic
   (`early_exit_probability` / `early_exit_after_n_steps` / `early_exit_after`), or
   (b) reaching the end of the variant's step list (terminal `/hbw/store` for completing variants).
4. Keep everything else identical: seed handling, call-time knob reads, `RESOURCE_CAPACITIES`,
   event-log columns, two-regime bursty arrivals, hbw priority queue (spec `priority_order`),
   vgr FIFO, per-step fixed resources, early-exit logic, intra-case concurrency
   (`concurrent_with_previous`), no file I/O, no observed case ids, no state across calls.
5. Do NOT tune any spec parameter (durations, failure probabilities, variant probabilities,
   early-exit probabilities, arrival distributions) to hit KPIs — the Beta posterior-mean
   failure probabilities are intentionally above raw rates.

## Expected post-fix sanity (seed 1, 3183 s window)
- Completed cases (reached /hbw/store): small positive number (observed 3/18).
- Early exits dominate; WIP at T far below cases entered; failure rate ~4–12%.
- MR3: FAILURES_ENABLED=False → failure rate exactly 0, flow time not increased.
- MR1: +1 capacity at hbw_2 → mean waiting not increased.

## Status
BLOCKED. The spec is complete and correct; the remaining gap is a compiler
code-generation defect (failure handling), and the patch cannot be applied because
neither the evaluator agent nor the coding agent has write access to
`src/genai4simpy_agent/compiler.py` or `simulation.py`. A human (or an agent with a
general file-write tool) must apply the one-line compiler change, then recompile and
re-run the three deterministic checks.
