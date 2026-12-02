# Control Policies — Fischertechnik Lab A

## Queue Disciplines

### HBW (Home Bucket Warehouse) — Activity Priority

| Property | Value |
|---|---|
| Discipline | Activity-based priority queue |
| FIFO agreement | 55.9% (rejected) |
| Best rule | activity_priority (97.1% agreement, 34 decisions) |
| Priority order | 1. `/hbw/store` → 2. `/hbw/store_empty_bucket` → 3. `/hbw/get_empty_bucket` → 4. `/hbw/unload` |

**Rationale**: HBW resources are heavily contested with 18.1% prioritization share in waiting times. The learned priority order shows that storing completed workpieces (`/hbw/store`) takes highest priority, followed by returning empty buckets, then fetching new empty buckets, with unloading new workpieces at lowest priority.

**Implementation**: Use `simpy.PriorityResource` for hbw_1 and hbw_2 with priority values [1, 2, 3, 4] mapping to the activity order above.

### VGR (Vertical Gantry Robot) — FIFO

| Property | Value |
|---|---|
| Discipline | FIFO |
| FIFO agreement | 100% (10 decisions) |
| Overtaking | None observed |

**Rationale**: VGR resources consistently serve the oldest waiting step first. No overtaking detected.

### All Other Resource Classes — FIFO (Default)

No contention observed (0% contention share) for ov, mm, sm, wt, pm, dm, hw. FIFO is the default assumption.

## Release Control

| Property | Value |
|---|---|
| Verdict | **Open (bursty releases)** |
| Total releases | 18 |
| Max WIP | 12 |
| Time-averaged WIP | 7.1 |
| Burst count | 7 |
| Mean burst size | 2.57 (range: 1–8) |
| Burst IAT (mean) | 1.59 s |
| Gap IAT (mean) | 377.5 s |
| Completion-triggered | 0% (no lift over chance) |

**Rationale**: Releases come in bursts of 1-8 cases with long gaps (mean 377.5 s) between bursts. No completion-triggered release pattern detected (0% within 5s/30s of completions).

**Implementation**: Model as an open arrival stream with a two-regime inter-arrival process:
- Gap process: exponential with mean 377.5 s between bursts
- Burst process: geometric with mean size 2.57, inter-arrival within burst mean 1.59 s

## Intra-Case Concurrency

| Overlapping Pair | Count | Mean Overlap (s) |
|---|---|---|
| `/hbw/store_empty_bucket` → `/ov/burn` | 4 | 39.8 |
| `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` | 3 | 35.8 |

50% of cases show at least one overlapping step pair. The dominant pattern is `/hbw/store_empty_bucket` overlapping with the next processing step, indicating the next step is requested before the previous releases its resource.

**Modelled concurrent pairs**:
- `/hbw/store_empty_bucket` || `/ov/burn`
- `/hbw/store_empty_bucket` || `/vgr/pick_up_and_transport`

**Implementation**: Request the next resource before releasing the current one (or model as concurrent SimPy processes).

## Failure Handling

| Property | Value |
|---|---|
| Failure count | 8 (4.2% of 192 activity instances) |
| Status codes | 418 (7), 401 (1) |
| Handling | **Retryable** — operation retries and eventually succeeds |

**Implementation**: Model failures as transient — the activity retries until success, then the workpiece continues through the process.

## Waiting Time Causes

| Resource Class | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|
| hbw | 289.0 | 19.1% | 18.1% | 62.8% |
| vgr | 26.4 | 51.6% | 0.0% | 48.4% |
| mm | 6.2 | 0.0% | 0.0% | 100% |
| ov | 6.2 | 0.0% | 0.0% | 100% |
| wt | 5.5 | 0.0% | 0.0% | 100% |
| sm | 2.7 | 0.0% | 0.0% | 100% |
| pm | 3.2 | 0.0% | 0.0% | 100% |
| dm | 4.1 | 0.0% | 0.0% | 100% |
| hw | 3.9 | 0.0% | 0.0% | 100% |

**Key insight**: 63% of hbw waiting is extraneous (resource idle while case waits) — delay is caused by hand-off/transport/release control, not resource contention. Only vgr shows material contention (51.6%).

## JSON Spec

```json
{
  "queue_discipline": {
    "hbw": "priority",
    "vgr": "fifo"
  },
  "priority_order": {
    "hbw": ["/hbw/store", "/hbw/store_empty_bucket", "/hbw/get_empty_bucket", "/hbw/unload"]
  },
  "release_rule": "open (bursty releases)",
  "intra_case_concurrency": "/hbw/store_empty_bucket || /ov/burn; /hbw/store_empty_bucket || /vgr/pick_up_and_transport",
  "evidence": {
    "hbw_fifo_agreement": 0.559,
    "vgr_fifo_agreement": 1.0,
    "hbw_best_rule": "activity_priority",
    "vgr_best_rule": "FIFO"
  }
}
```
