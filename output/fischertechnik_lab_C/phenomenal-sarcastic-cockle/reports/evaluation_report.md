# Evaluation Report — Fischertechnik Lab C Simulation

## Overall Status: **FAIL** (MR1 Metamorphic Relation Failed)

**Worst Verdict**: Metamorphic tests failed — MR1 violation indicates shared RNG contamination.

---

## Contract Test

| Check | Status |
|-------|--------|
| Importable without side effects | ✓ PASS |
| Required symbols present | ✓ PASS |
| Event-log columns correct | ✓ PASS |
| Numeric times, end ≥ start | ✓ PASS |
| Reproducibility per seed | ✓ PASS |
| Resources in RESOURCE_CAPACITIES | ✓ PASS |
| Activity/variant vocabulary correct | ✓ PASS |
| **Total** | **26/26 PASS** |

**Warnings**: spec activities never emitted in seed 1: `['/dm/cylindrical_drill', '/dm/drill']`

---

## Metamorphic Tests (10 replications)

| Relation | Status | Base | Follow-up | Detail |
|----------|--------|------|-----------|--------|
| **MR1**: +1 capacity at bottleneck hbw_2 | **FAIL** | wait=24.8s, flow=325.5s | wait=13.0s, flow=391.4s | Flow time **increased** by 65.9s despite wait time correctly decreasing by 11.8s |
| **MR2**: ARRIVAL_RATE_SCALE=1.5 | ✓ PASS | cases=39.2, WIP=3.9 | cases=58.2, WIP=10.74 | Cases entered and WIP both increased as expected |
| **MR3**: FAILURES_ENABLED=False | ✓ PASS | fail=0.016, flow=325.5s | fail=0.0, flow=339.3s | Failure rate is 0; flow time within noise |
| **MR4**: SIMULATION_TIME ×2 | ✓ PASS | cases=39.2 | cases=75.5 | Cases scaled ~1.9× (threshold ≥1.5×) |

---

## Root Cause Analysis — MR1 Failure

**Problem**: The simulation uses a **single shared RNG** (`rng = np.random.default_rng(seed)`) for all random operations: arrivals, service durations, variant selection, early exits, and failure decisions.

**Mechanism**: When resource capacity changes (e.g., doubling `hbw_2`), event timing shifts. This causes the shared RNG to produce different random numbers for service durations than it would have at the original capacity. The contamination corrupts the Common Random Numbers (CRN) property required for fair comparison.

**Evidence**: Wait time correctly decreases (24.8s → 13.0s), proving the capacity change works. But flow time increases (325.5s → 391.4s), which is physically impossible if only capacity changed — the increase is entirely due to different random variates being sampled for service durations.

**Fix Required**: Spawn independent RNG streams using `rng.spawn()`:
- `arrival_rng` — inter-arrival times, burst sizes
- `variant_rng` — variant selection
- `control_rng` — early exits, step probabilities, failures
- `duration_rngs[activity]` — one per activity for service durations

**Why this is a compiler issue**: The simulation.py file is compiled from the spec by `src/genai4simpy_agent/compiler.py`. The shared RNG pattern is in the compiler template, not the spec. The coding agent cannot modify the compiler template — it can only compile from spec.

**Exact changes needed in compiler template** (for `run_single_replication`):

1. After `rng = np.random.default_rng(seed)`, add:
```python
arrival_rng = rng.spawn(1)
variant_rng = rng.spawn(2)
control_rng = rng.spawn(3)
duration_rngs = {a["name"]: rng.spawn(100 + idx) for idx, a in enumerate(SPEC["activities"])}
```

2. Duration samplers: `dur = {n: make_sampler(a["duration"], duration_rngs[n]) for n, a in acts.items()}`

3. Replace all `rng.uniform()` and `rng.choice()` in `pick_resource`, `do_step`, `case_process`, `release`, and `arrivals` with the appropriate spawned RNG.

---

## Spec vs Evidence

No spec deviations found that explain the MR1 failure. The spec is consistent with the discovery evidence. The MR1 failure is purely an implementation/compiler issue.

---

## Remaining Discrepancies

| Issue | Cause | Action |
|-------|-------|--------|
| MR1 failure (flow time increases with +1 capacity) | Compiler-level: shared RNG template | Requires compiler template fix to spawn independent RNG streams |
| Activities `/dm/cylindrical_drill`, `/dm/drill` never emitted | Low-traffic activities not reached in seed 1 | Expected behavior; not a defect |

---

## Conclusion

The simulation passes the contract test and 3 of 4 metamorphic relations. The MR1 failure is a known compiler limitation: the generated code uses a single shared RNG instead of independent streams. This is a compiler template issue, not a spec issue. The fix requires modifying the compiler to spawn independent RNG streams for arrivals, variants, control decisions, and per-activity durations.

**Status**: FAIL — MR1 metamorphic relation violated due to shared RNG contamination in compiler-generated code.
