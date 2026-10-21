# Variants

**Source:** `discover_variant_routings` (complete cases only)  
**Total variants:** 9  
**Complete cases:** 14 / 38

## Variant Mix

| Variant | Cases | Share | Completed | Early-exit prob. | Steps (main) |
|---|---|---|---|---|---|
| WF_101 | 6 | 15.8% | 2 | 66.7% | 16 |
| WF_102 | 5 | 13.2% | 2 | 60.0% | 13 |
| WF_103 | 5 | 13.2% | 0 | 100% | 13* |
| WF_104 | 5 | 13.2% | 2 | 60.0% | 19 |
| WF_105 | 4 | 10.5% | 2 | 50.0% | 14 |
| WF_108 | 3 | 7.9% | 2 | 33.3% | 15 |
| WF_109 | 4 | 10.5% | 0 | 100% | 13* |
| WF_1106 | 4 | 10.5% | 2 | 50.0% | 14 |
| WF_1107 | 2 | 5.3% | 2 | 0.0% | 15 |

*WF_103 and WF_109 have no complete cases; routing inferred from longest partial sequence.

## Routing Sequences

### WF_101 (16 steps)
```
hbw/unload → vgr/transport → hbw/store_empty_bucket → vgr/transport(concurrent)
→ ov/burn → ov/temper → wt/transport → mm/mill → mm/deburr → sm/sort
→ vgr/transport → hw/human_review → hbw/get_empty_bucket
→ vgr/transport(concurrent) → vgr/transport → hbw/store
```
**Early exits:** after `/hw/human_review` (75%), after `/vgr/pick_up_and_transport` (25%)

### WF_102 (13 steps)
```
hbw/unload → vgr/transport → ov/burn → wt/transport → mm/drill → sm/transport
→ dm/lower → vgr/transport → hw/human_review → vgr/transport
→ hbw/get_empty_bucket(concurrent) → vgr/transport(concurrent) → hbw/store
```
**Alternate (50%):** includes `/hbw/store_empty_bucket` after initial transport
**Early exits:** at `/hbw/unload` failure (33%), after `/hw/human_review` (33%), after `/vgr` failure (33%)

### WF_103 (13 steps — no complete cases)
```
hbw/unload → vgr/transport → hbw/store_empty_bucket → vgr/transport(concurrent)
→ ov/burn → ov/temper → wt/transport → mm/mill → mm/deburr → sm/transport
→ pm/punch_recesses → vgr/transport → hw/human_review
```
**Early exits:** after `/ov/burn` (20%), after `/hw/human_review` (80%)

### WF_104 (19 steps — longest variant)
```
hbw/unload → vgr/transport → hbw/store_empty_bucket → ov/burn(concurrent)
→ wt/transport → mm/mill → sm/sort → vgr/transport → vgr/transport
→ wt/transport → mm/deburr → sm/transport → pm/punch_gill → vgr/transport
→ hw/human_review → vgr/transport → hbw/get_empty_bucket(concurrent)
→ vgr/transport(concurrent) → hbw/store
```
**Alternate (50%):** omits `/hbw/store_empty_bucket`
**Early exits:** at `/hbw/unload` failure (33%), after `/ov/burn` (33%), after `/hw/human_review` (33%)

### WF_105 (14 steps)
```
hbw/unload → vgr/transport → hbw/store_empty_bucket → vgr/transport(concurrent)
→ ov/burn → wt/transport → mm/deburr → sm/sort → vgr/transport
→ hw/human_review → vgr/transport → hbw/get_empty_bucket(concurrent)
→ vgr/transport(concurrent) → hbw/store
```
**Alternate (50%):** different vgr transport ordering before store
**Early exits:** after `/sm/sort` (100% of exits)

### WF_108 (15 steps)
```
hbw/unload → vgr/transport → hbw/store_empty_bucket → ov/burn(concurrent)
→ wt/transport → mm/drill → mm/deburr → sm/sort → vgr/transport
→ vgr/transport → hw/human_review → hbw/get_empty_bucket
→ vgr/transport(concurrent) → vgr/transport → hbw/store
```
**Early exits:** after `/hw/human_review` (100% of exits)

### WF_109 (13 steps — no complete cases)
```
hbw/unload → vgr/transport → hbw/store_empty_bucket → vgr/transport(concurrent)
→ ov/burn → ov/temper → wt/transport → mm/mill → mm/deburr → sm/transport
→ pm/punch_ribbing → vgr/transport → hw/human_review
```
**Early exits:** after `/hw/human_review` (100%)

### WF_1106 (14 steps)
```
hbw/unload → vgr/transport → hbw/store_empty_bucket → ov/burn(concurrent)
→ wt/transport → mm/mill → sm/transport → dm/cylindrical_drill → vgr/transport
→ hw/human_review → hbw/get_empty_bucket → vgr/transport(concurrent)
→ vgr/transport → hbw/store
```
**Alternate (50%):** uses `/mm/transport_from_to` instead of `/mm/mill`
**Early exits:** after `/dm/cylindrical_drill` (50%), after `/hw/human_review` (50%)

### WF_1107 (15 steps)
```
hbw/unload → vgr/transport → hbw/store_empty_bucket → vgr/transport(concurrent)
→ ov/burn → wt/transport → mm/transport_from_to → sm/transport → pm/punch_ribbing
→ vgr/transport → hw/human_review → hbw/get_empty_bucket
→ vgr/transport(concurrent) → vgr/transport → hbw/store
```
**Alternate (50%):** uses `/mm/mill` + `/pm/punch_recesses` instead
**Early exits:** none (both cases completed)

## Common Backbone

All variants share:
1. **Entry:** `hbw/unload` → `vgr/transport` → (optional `hbw/store_empty_bucket`)
2. **Primary:** `ov/burn` → (optional `ov/temper`) → `wt/transport` → machining
3. **Secondary:** variant-specific (mill, drill, punch, sort)
4. **Review:** `hw/human_review`
5. **Exit:** (optional `hbw/get_empty_bucket`) → `vgr/transport` → `hbw/store`

## Conditional Steps

- `/hbw/store_empty_bucket`: Present in most variants, absent in some WF_102/WF_104 alternate routings
- `/hbw/get_empty_bucket`: Present in complete cases of most variants (bucket handling before final store)
- `/ov/temper`: Only in WF_101, WF_103, WF_109
