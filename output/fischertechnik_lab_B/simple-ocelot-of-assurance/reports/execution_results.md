# Execution Results — Fischertechnik Lab B (simple-ocelot-of-assurance)

Model: `reports/simulation/simulation.py` — compiled deterministically from the typed simulation spec
by `compile_spec_to_simulation` (3394 lines). Output contract v2.

## 1. Execution (`execute_simulation`, seed 1)

Ran clean, no errors. Activity counts (rows per activity):

| activity | rows | | activity | rows |
|---|---|---|---|---|
| /vgr/pick_up_and_transport | 98 | | /ov/burn | 26 |
| /hbw/unload | 30 | | /hbw/store_empty_bucket | 25 |
| /wt/pick_up_and_transport | 30 | | /hw/human_review | 19 |
| /mm/deburr | 17 | | /mm/mill | 13 |
| /hbw/get_empty_bucket | 13 | | /sm/sort | 14 |
| /sm/transport | 12 | | /ov/temper | 10 |
| /hbw/store | 10 | | /mm/drill | 7 |
| /pm/punch_recesses | 3 | | /pm/punch_ribbing | 3 |
| /mm/transport_from_to | 3 | | /dm/lower | 3 |
| /dm/cylindrical_drill | 2 | | /pm/punch_gill | 1 |

**cases: 30, rows: 339** (horizon 5943.71 s).

## 2. Contract test (`run_contract_test`)

**PASS — 25/25 checks, 0 failed, 0 warnings.**
Evidence: `reports/evidence/contract_test.json`.
Covers: importable without side effects; required symbols (`run_single_replication`,
`RESOURCE_CAPACITIES`, `SIMULATION_TIME`, `ARRIVAL_RATE_SCALE`, `FAILURES_ENABLED`);
event-log columns incl. `case_arrival`/`queue_enter`; numeric times; `end >= start`;
reproducibility per seed (1,1,2); resource capacities; activity/variant vocabulary;
no hard-coded observed case ids; no file I/O; knobs read at call time.

## 3. Behavioural check (`run_behavioural_check`, 30 replications)

**Verdict: PARTIAL** (rule: PASS if all |bias| ≤ 20% on the four headline KPIs; FAIL if any > 50%).

| KPI | observed | sim mean | 95% PI | bias % |
|---|---|---|---|---|
| completed_cases | 14 | 11.73 | [4.45, 21.0] | −16.2% |
| cases_entered | 38 | 37.83 | [18.0, 62.9] | −0.4% |
| wip_at_T | 24 | 26.1 | [13.6, 41.9] | +8.8% |
| flow_time_completed_s | 710.3 | 642.1 | [455.7, 1168.4] | −9.6% |
| time_in_system_all_s | 539.3 | 443.8 | [298.6, 823.2] | −17.7% |
| failure_rate | 0.020 | 0.022 | [0.006, 0.037] | +10.3% |
| overlapping_steps_per_case | 1.571 | 1.208 | [0.709, 1.75] | **−23.1%** |
| mean_wip | 5.913 | 4.464 | [1.20, 15.47] | −24.5% |
| idle_s | 268.0 | 194.6 | [20.7, 714.3] | −27.4% |

Supporting: activity MAPE 7.6% (PI [3.7, 16.8]); activity coverage 0.98; variant JSD 0.046;
utilisation MAE 4.5 pp. Waiting by class (obs vs sim, s): hbw 144.8 vs 84.2 (largest gap),
vgr 23.0 vs 36.2, ov 5.0 vs 5.1, wt 4.7 vs 0.8, dm 2.3 vs 0.1, hw 2.9 vs 1.2, mm 4.9 vs 0.0,
pm 1.9 vs 0.1, sm 2.3 vs 0.1.
Distances: cycle-time EMD 63.1 s; arrival EMD 328.3 s; 2-gram JSD 0.034.
Release spacing median: observed 3.2 s vs sim 20.5 s.

Findings:
1. `overlapping_steps_per_case` bias −23.1% is the only headline KPI outside the 20% tolerance
   (all others ≤ 20%).
2. Activity coverage 0.98 — rare branches missing in some replications.
3. Median case release spacing sim 20 s vs observed 3 s (arrival EMD 328 s) — burst/gap
   arrival parameters under-represent the observed short intra-burst spacing.

## 4. Metamorphic tests (`run_metamorphic_tests`, 10 replications)

| relation | status | base | follow-up |
|---|---|---|---|
| MR1 +1 capacity at vgr_1 (util 0.51) | pass | wait 27.7, flow 447.3 | wait 20.7, flow 349.1 |
| MR2 ARRIVAL_RATE_SCALE=1.5 | pass | cases 39.4, WIP 4.18 | cases 50.8, WIP 6.79 |
| MR3 FAILURES_ENABLED=False | **fail** | fail 0.021, flow 447.344 | fail 0.0, flow 601.908 |
| MR4 SIMULATION_TIME ×2 | pass | 39.4 | 80.5 |

MR3 fails: with failures disabled the failure rate is correctly 0, but mean flow time
**increases** 447.3 s → 601.9 s (+154.6 s). Root cause is the compiler's single shared
`rng = np.random.default_rng(seed)` (line 3245): toggling `FAILURES_ENABLED` changes how many
uniforms are consumed by the failure test (`rng.uniform() < p_fail`, line 3291), which reshuffles
every subsequent draw from the same stream (service durations, resource tie-breaks, early-exit,
step-probability, arrivals). This is a common-random-numbers (CRN) defect, not a spec error.

## 5. Write-path determination (CRN fix applicability)

`compile_spec_to_simulation` takes **no parameters** (signature: `compile_spec_to_simulation()` —
empty parameter object). It accepts no raw Python code, no patch/diff, no RNG-wiring option, and
no override of generated code. The spec (sections `assumptions`, `control_policies`, `arrivals`,
`window`, `initial_state`, and the remaining sections) contains **no RNG-wiring field** — the
compiler's single shared `rng` is fixed by the compiler, not the spec. No tool in the builder
toolset can create or modify `simulation.py` directly (no file-write/edit tool exists; the only
writer is the compiler).

**NO WRITE PATH: `compile_spec_to_simulation()` has an empty parameter list (no code/patch/RNG
option) and no other tool can write or edit simulation.py, so the CRN fix cannot be applied
without a spec change or a compiler change — both outside this agent's authority.**

The CRN fix is therefore a **change request** for the compiler owner: replace the single shared
`rng` with independent deterministically-seeded streams per stochastic source
(`_stream(seed, *tags)` via `zlib.crc32`-tagged `SeedSequence`), keeping `random.seed(seed)` /
`np.random.seed(seed)` at the top of `run_single_replication`, dedicated streams for variant,
arrival (burst_size / intra_burst_iat / inter_burst_gap / initial_burst / interarrival),
per-(case,step,attempt) service, per-(case,step,attempt) failure, and per-case early-exit /
step-prob / tie-break draws. Expected effect: MR3 flow time with failures disabled should no
longer exceed the with-failures value (first-attempt service draws identical across modes).

## 6. Headline KPIs outside tolerance → responsible spec element

- `overlapping_steps_per_case` (−23.1%): `control_policies.intra_case_concurrency` — only two
  concurrent pairs are modelled (`/hbw/store_empty_bucket || /ov/burn`,
  `|| /vgr/pick_up_and_transport`); the spec's own assumption notes smaller overlaps
  (`/hbw/get_empty_bucket → /vgr` 6 cases, `/vgr → /hbw/get_empty_bucket` 5 cases,
  `/hbw/store_empty_bucket → /wt` 3 cases) were treated as sequential.
- `mean_wip` (−24.5%) / `idle_s` (−27.4%): `arrivals` (two_regime_bursts parameters) plus
  `assumptions` on inter-step hand-off latency — sim under-releases relative to observed spacing
  (median 20.5 s vs 3.2 s), so WIP and idle time run low.
- `time_in_system_all_s` (−17.7%): same arrival-spacing driver plus the early-exit probabilities
  in `variants` (24 of 38 observed cases exit early; spec models this via
  `early_exit_probability`).
