# Evaluation Report — armored-succinct-manatee

**Status: FAIL** — Two critical bugs in simulation.py remain unfixed. The coding agent lacks file-editing capability and cannot apply the required patches.

**Date:** 2025-01-15  
**Iterations:** 1 (bugs identified but not fixable by available tooling)

---

## Bugs Identified (UNFIXED)

| # | Line | Current | Required | Impact |
|---|------|---------|----------|--------|
| 1 | 2306 | `CONCURRENCY_JOIN = "end"` | `CONCURRENCY_JOIN = "next"` | Background (concurrent) steps are joined only at end of case, not before the next non-concurrent step. This causes incorrect overlapping step semantics. |
| 2 | 2406 | `yield simpy.AllOf(env, background)` | `yield simpy.AllOf(env, *background)` | `simpy.AllOf` requires unpacked iterable. Without `*`, the list is passed as a single argument, causing runtime errors or incorrect synchronization. |

**Root cause:** Both bugs are in the compiler template (`src/genai4simpy_agent/compiler.py`), not the spec. Recompiling from spec regenerates the same buggy code.

---

## Test Results (with bugs present)

### Contract Test: PASS
- 26/26 checks passed
- Warning: spec activity `/dm/cylindrical_drill` never emitted in seed 1

### Behavioural Check: PASS
| KPI | Ground Truth | Sim Mean | 95% PI | Bias % |
|-----|--------------|----------|--------|--------|
| Completed cases | 13 | 13.23 | [6.73, 24.83] | +1.8% |
| Flow time (completed) | 597.5s | 645.8s | [500.5, 1090.0] | +8.1% |
| Time in system (all) | 430.6s | 399.4s | [299.2, 680.9] | -7.2% |
| Overlapping steps/case | 1.46 | 1.26 | [0.78, 1.72] | -13.9% |
| Failure rate | 0.013 | 0.013 | [0.006, 0.022] | +1.0% |
| Mean WIP | 6.07 | 4.80 | [1.87, 12.71] | -20.9% |

**Verdict:** PASS — all key KPI biases ≤ 20%

### Metamorphic Tests: FAIL (1/4 failed)

| Relation | Status | Detail |
|----------|--------|--------|
| MR1: +1 capacity at bottleneck | **FAIL** | Flow time increased from 317.7s to 432.3s (should decrease or stay same) |
| MR2: ARRIVAL_RATE_SCALE=1.5 | PASS | Cases entered: 32.1 → 53.6 ✓ |
| MR3: FAILURES_ENABLED=False | PASS | Failure rate 0, flow time not increased ✓ |
| MR4: SIMULATION_TIME ×2 | PASS | Cases entered: 32.1 → 72.0 (2.24×) ✓ |

**MR1 Failure Analysis:** The `CONCURRENCY_JOIN = "end"` bug causes incorrect synchronization of concurrent steps. When capacity is increased, the incorrect join semantics interact with scheduling in ways that can paradoxically increase flow time. This is a logic error, not a statistical fluctuation.

---

## Spec vs Evidence

No spec deviations found that explain the KPI gaps. The behavioural check passes despite the bugs, suggesting the bugs primarily affect metamorphic relations (structural correctness) rather than aggregate KPIs in this workload.

---

## Remaining Discrepancies

1. **MR1 failure** — caused by Bug 1 (`CONCURRENCY_JOIN = "end"`). This is an implementation error, not a modelling decision.
2. **Mean WIP bias (-20.9%)** — borderline; may improve with Bug 1 fix since incorrect concurrency semantics affect WIP calculations.
3. **Overlapping steps bias (-13.9%)** — directly caused by Bug 1; concurrent steps are not properly synchronized.

---

## Required Action

The compiler source `src/genai4simpy_agent/compiler.py` must be patched:
1. Change `CONCURRENCY_JOIN = "end"` to `CONCURRENCY_JOIN = "next"` in the template
2. Change `simpy.AllOf(env, background)` to `simpy.AllOf(env, *background)` in the template

Then recompile `simulation.py` and re-run all tests.

---

## Final Verdict: FAIL

- Contract: PASS
- Behavioural: PASS  
- Metamorphic: **FAIL** (MR1)
- Overall: **FAIL** (worst of three)

The model has two unfixed compiler bugs that cause incorrect concurrency semantics. MR1 failure confirms structural logic errors. The behavioural check passes by coincidence — the bugs do not significantly affect aggregate KPIs for this particular workload, but the model is not structurally correct.
