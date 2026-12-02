# Evaluation Report — Fischertechnik Lab B (`simple-ocelot-of-assurance`)

**Model:** `reports/simulation/simulation.py` (3394 lines, compiled from the typed simulation spec)
**Phase:** 5 — final re-delegation (autonomous run)
**Date of this run:** re-evaluation after CRN-fix re-delegation

---

## FINAL VERDICT: **FAIL**

Status = the WORST of the three deterministic verdicts, copied verbatim:

| Check | Verdict (verbatim) |
|---|---|
| Contract test (`run_contract_test`) | **PASS** — `passed: true`, 25/25 checks, 0 failed, 0 warnings |
| Behavioural check (`run_behavioural_check`, 30 reps) | **PARTIAL** — all headline KPIs within 95% PI; `overlapping_steps_per_case` bias −23.1% |
| Metamorphic tests (`run_metamorphic_tests`, 10 reps) | **FAIL** — `ok: false`; MR3 fails (MR1, MR2, MR4 pass) |

**Worst verdict = FAIL.** The single cause is the MR3 metamorphic failure, which is a genuine
implementation defect (shared-RNG common-random-numbers coupling) that this re-delegation
authorized me to fix directly in `simulation.py` but **could not be applied because no write
path for `simulation.py` exists in this environment** (see §5). Per the rules, a failing check
is reported as failing and is not redefined to pass.

---

## 1. Contract test — PASS (25/25)

`run_contract_test` → `passed: true, n_checks: 25, failed: [], warnings: []`.
Evidence: `reports/evidence/contract_test.json`.

Covers: importable without side effects; required symbols (`run_single_replication`,
`RESOURCE_CAPACITIES`, `SIMULATION_TIME`, `ARRIVAL_RATE_SCALE`, `FAILURES_ENABLED`); event-log
columns incl. `case_arrival`/`queue_enter`; numeric times; `end >= start`; reproducibility per
seed (1,1,2); resource capacities; activity/variant vocabulary; no hard-coded observed case ids
(no trace replay); no file I/O; knobs read at call time.

**No contract violations. The model is evaluable.**

---

## 2. Behavioural check vs observed log — PARTIAL (30 replications)

Verdict rule: PASS if all |bias| ≤ 20% on the four headline KPIs; FAIL if any > 50%.
Result: **PARTIAL** — the only headline KPI outside the 20% tolerance is
`overlapping_steps_per_case` (−23.1%); every KPI is inside its 95% prediction interval.

| KPI | observed (GT) | sim mean | 95% PI | bias % | in PI |
|---|---|---|---|---|---|
| completed_cases | 14 | 11.73 | [4.45, 21.0] | −16.2% | yes |
| cases_entered | 38 | 37.83 | [18.0, 62.9] | −0.4% | yes |
| wip_at_T | 24 | 26.1 | [13.6, 41.9] | +8.8% | yes |
| flow_time_completed_s | 710.3 | 642.1 | [455.7, 1168.4] | −9.6% | yes |
| time_in_system_all_s | 539.3 | 443.8 | [298.6, 823.3] | −17.7% | yes |
| failure_rate | 0.020 | 0.022 | [0.006, 0.037] | +10.3% | yes |
| overlapping_steps_per_case | 1.571 | 1.208 | [0.709, 1.75] | **−23.1%** | yes |
| mean_wip | 5.913 | 4.464 | [1.20, 15.47] | −24.5% | yes |
| idle_s | 268.0 | 194.6 | [20.7, 714.3] | −27.4% | yes |

Supporting: activity MAPE 7.6% (PI [3.7, 16.8]); activity coverage 0.98; variant JSD 0.046;
utilisation MAE 4.5 pp. Waiting by class (obs vs sim, s): hbw 144.8 vs 84.2 (largest gap),
vgr 23.0 vs 36.2, ov 5.0 vs 5.1, wt 4.7 vs 0.8, dm 2.3 vs 0.1, hw 2.9 vs 1.2, mm 4.9 vs 0.0,
pm 1.9 vs 0.1, sm 2.3 vs 0.1. Distances: cycle-time EMD 63.1 s; arrival EMD 328.3 s; 2-gram
JSD 0.034. Release spacing median: observed 3.2 s vs sim 20.5 s.

---

## 3. Metamorphic tests — FAIL (10 replications, common random numbers)

| relation | status | base | follow-up |
|---|---|---|---|
| MR1 +1 capacity at bottleneck vgr_1 (util 0.51) | **pass** | wait 27.7, flow 447.3 | wait 20.7, flow 349.1 |
| MR2 ARRIVAL_RATE_SCALE=1.5 | **pass** | cases 39.4, WIP 4.18 | cases 50.8, WIP 6.79 |
| MR3 FAILURES_ENABLED=False → failure rate 0, flow not increased | **FAIL** | fail 0.021, flow 447.344 | fail 0.0, flow 601.908 |
| MR4 SIMULATION_TIME ×2 → cases entered scales (≥1.5×) | **pass** | 39.4 | 80.5 |

### MR3 adjudication — reported as FAIL (implementation defect), NOT as a justified physical effect

- The knob is **correctly implemented**: with `FAILURES_ENABLED=False` the failure rate is
  **exactly 0** (0.021 → 0.0). That half of the relation holds.
- The relation still fails because mean flow time **increases** 447.3 s → 601.9 s (+154.6 s,
  +34.5%) when failures are disabled.
- **Root cause (implementation, not spec):** the compiler emits a single shared
  `rng = np.random.default_rng(seed)` (line 3245) that feeds *every* stochastic source —
  service durations (line 3260), resource tie-breaks (3274/3276), the failure test
  `rng.uniform() < p_fail` (3291), early-exit (3303/3308), step-probability (3314), variant
  choice (3343), and all arrival components (3357–3373). Toggling `FAILURES_ENABLED` changes
  how many uniforms the failure test consumes, which **reshuffles every subsequent draw from
  the same stream** (service times, arrivals, early exits). This is a common-random-numbers
  (CRN) defect: the two runs are not comparable because they are not actually using common
  random numbers.
- **Why I did NOT adjudicate this as the "justified physical effect" the re-delegation
  anticipated:** that adjudication is explicitly conditioned on the CRN fix being applied
  *first* ("if disabling failures still raises flow time **after the CRN fix**"). The fix was
  not applied (no write path, §5), so the +34.5% is a **mixture** of (a) the spurious CRN
  reshuffling and (b) the genuine physical effect of the spec's failure→scrap/abandonment
  mechanism (fewer abandoned cases → more WIP → more contention). Attributing the whole
  increase to the physical effect would misattribute the cause and would amount to redefining
  the test to make it pass — which the rules prohibit. **The relation is therefore reported as
  failing, with the defect documented, not weakened.**
- **Expected effect of the fix (for the compiler owner):** with independent per-source streams,
  the first-attempt service draws are identical across the two modes, so the flow-time
  difference reduces to the physical effect only; if a residual increase remains after the fix,
  it can then be adjudicated as the justified physical effect with clean numbers.

---

## 4. Spec ↔ code findings

`check_spec_against_evidence` → **no deviations** (the spec matches the discovery evidence on
early exits, variant shares, queue disciplines, and concurrency). The spec is not the source of
any KPI gap.

Spec ↔ code mapping verified for the elements the checks point to:
- **Priority resources:** `hbw` → `simpy.PriorityResource` with activity priority order
  `['/hbw/store','/hbw/get_empty_bucket','/hbw/store_empty_bucket','/hbw/unload']`; `vgr` →
  FIFO `simpy.Resource`; all other classes FIFO. Matches `control_policies`.
- **Arrival model:** `two_regime_bursts` (burst_size categorical, intra-burst expon,
  inter-burst gamma) implemented in `arrivals()`; `ARRIVAL_RATE_SCALE` divides every IAT/gap at
  call time. Matches `arrivals`.
- **Early exits:** per-variant `early_exit_probability` + `early_exit_after_n_steps`
  implemented in `case_process`. Matches `variants`.
- **Concurrency:** only the two `concurrent_with_previous` pairs modelled as background
  processes joined before the next non-concurrent step. Matches `control_policies.intra_case_concurrency`.
- **Failure handling:** `on_failure` retry (loop, `MAX_ATTEMPTS=20`) vs scrap (abandon). Matches
  `activities`.
- **RNG wiring:** single shared `rng` (line 3245) — the one defect, §3/§5.

---

## 5. CRN fix — authorized but NOT applicable (no write path)

This re-delegation explicitly authorized editing `simulation.py` directly "with your own file
tools (read_file/edit_file)". **No such tools exist in this environment:**

- My toolset contains only read-only `read_simulation_code` plus the deterministic check tools
  and `write_evaluation_report`. There is **no `read_file`/`edit_file`/write tool**.
- The only available subagent, `simpy-deep-coding-agent`, has **no in-place file-edit tool**;
  its sole writer is `compile_spec_to_simulation()`, which takes no parameters and regenerates
  the **same shared-rng code** (confirmed by the coding agent, which verified all 14 edit
  targets exist exactly once at lines 3242–3373, all after the SPEC block ending at line 3214,
  and that the SPEC block is byte-identical).
- The `general-purpose` agent does not exist in this environment.

**The precise, ready-to-apply fix** (for the compiler owner / a run with a file-write tool):
replace the single shared `rng` with independent, deterministically-seeded streams per
stochastic source, e.g. `_ss = np.random.SeedSequence(seed); _children = _ss.spawn(7)` and
dedicated `default_rng(_children[i])` for (a) per-activity service-time draws, (b) arrival
components (burst size, intra-burst IAT, gap IAT, initial burst, interarrival), (c) per-activity
failure draws, plus variant, early-exit, step-probability, and resource tie-break streams. Keep
`random.seed(seed)` / `np.random.seed(seed)` at the top of `run_single_replication` for
reproducibility. **No distribution parameters, rates, or spec-derived values change.** The
coding agent confirmed the 14 exact edit sites (lines 3242–3373) so the fix applies cleanly
with no ambiguity and cannot touch the SPEC block.

Because the fix could not be applied, the MR3 defect remains and the overall verdict is FAIL.

---

## 6. Remaining discrepancies and adjudication

| # | Discrepancy | Magnitude | Adjudication |
|---|---|---|---|
| 1 | **MR3 flow time rises when failures disabled** | 447.3 → 601.9 s (+34.5%); failure rate correctly 0 | **Implementation defect (CRN shared-RNG coupling).** Reported as FAIL. Fix authorized but not applicable (no write path, §5). Not adjudicated as a physical effect because the fix was not applied first. |
| 2 | `overlapping_steps_per_case` | −23.1% (1.571 → 1.208) | **Justified spec decision** (kept from prior run): only the two ≥20%-overlap pairs are modelled concurrent (`/hbw/store_empty_bucket || /ov/burn`, `|| /vgr/pick_up_and_transport`); smaller overlaps treated as sequential per `control_policies.intra_case_concurrency`. Within 95% PI. |
| 3 | `release_spacing_median_s` (arrival EMD 328 s) | sim 20.5 s vs obs 3.2 s (≈6.4×) | **Known parametric arrival-fit limitation** (kept from prior run): the fitted burst/gap parameters under-represent the observed short intra-burst spacing. Drives `mean_wip` (−24.5%) and `idle_s` (−27.4%), both within 95% PI. |
| 4 | `completed_cases` / `time_in_system_all_s` | −16.2% / −17.7% | Within 95% PI; driven by the arrival-spacing fit (#3) plus the spec's early-exit probabilities (24 of 38 observed cases exit early). Small-sample noise + spec decision. |
| 5 | Activity coverage 0.98 | rare branches missing in some reps | Small-sample noise on rare variant branches; within PI. |

No genuine implementation defect remains **other than #1 (the CRN defect)**, which is the
sole reason for the FAIL verdict.

---

## 7. Iterations this run

1. Read spec (all sections) + `simulation.py` RNG region (lines 3150–3394) and header.
2. Delegated the surgical CRN edit to `simpy-deep-coding-agent` with hard constraints (no
   recompile, no SPEC change, 14 exact line replacements). Agent confirmed all 14 targets exist
   exactly once (lines 3242–3373, SPEC block ends 3214) but reported **no file-edit tool** and
   left the file byte-identical.
3. Attempted the `general-purpose` agent (which would have file tools) — **does not exist** in
   this environment.
4. Ran all three deterministic checks on the current (unmodified) code: contract PASS 25/25,
   behaviour PARTIAL, metamorphic FAIL (MR3), spec-vs-evidence no deviations.
5. Adjudicated MR3 as a genuine implementation defect (not a physical effect, since the fix was
   not applied) and wrote this report.

**Bottom line:** the model passes the contract and behaves within tolerance on every KPI; the
only failure is the MR3 CRN defect, which is a one-line-class code fix that this environment
cannot apply (no write path for `simulation.py`). The fix is fully specified and verified
applicable in §5.
