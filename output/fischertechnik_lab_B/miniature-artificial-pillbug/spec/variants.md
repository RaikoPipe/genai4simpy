# Variants Spec

9 product variants observed. Variant mix from all 38 released cases.

## Variant Summary

| Variant | Share | Cases | Completed | Early Exit Prob. | Steps |
|---|---|---|---|---|---|
| WF_101 | 15.8% | 6 | 2 | 66.7% | 16 |
| WF_102 | 13.2% | 5 | 2 | 60.0% | 13 |
| WF_103 | 13.2% | 5 | 0 | 100% | 13 |
| WF_104 | 13.2% | 5 | 2 | 60.0% | 19 |
| WF_105 | 10.5% | 4 | 2 | 50.0% | 14 |
| WF_108 | 7.9% | 3 | 2 | 33.3% | 15 |
| WF_109 | 10.5% | 4 | 0 | 100% | 13 |
| WF_1106 | 10.5% | 4 | 2 | 50.0% | 14 |
| WF_1107 | 5.3% | 2 | 2 | 0% | 15 |

## Common Backbone

All variants follow a common pattern:
1. **Unload** (`/hbw/unload` on `hbw_2`)
2. **Transport** (`/vgr/pick_up_and_transport` on `vgr_2`)
3. **Store empty bucket** (`/hbw/store_empty_bucket` on `hbw_2`) — optional in some variants
4. **Burn** (`/ov/burn`) — thermal processing
5. **Variant-specific processing** — milling, drilling, sorting, punching, tempering
6. **Human review** (`/hw/human_review` on `hw_1`) — quality check
7. **Store** (`/hbw/store` on `hbw_1`) — terminal activity

## Variant-Specific Routing

### WF_101 (15.8%) — 16 steps
`/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` → `/ov/burn` → `/ov/temper` → `/wt/pick_up_and_transport` → `/mm/mill` → `/mm/deburr` → `/sm/sort` → `/vgr/pick_up_and_transport` → `/hw/human_review` → `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/vgr/pick_up_and_transport` → `/hbw/store`

**Early exits:** 66.7% — at `/hw/human_review` (75%) or `/vgr/pick_up_and_transport` (25%)

### WF_102 (13.2%) — 13 steps
`/hbw/unload` → `/vgr/pick_up_and_transport` → `/ov/burn` → `/wt/pick_up_and_transport` → `/mm/drill` → `/sm/transport` → `/dm/lower` → `/vgr/pick_up_and_transport` → `/hw/human_review` → `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store`

**Early exits:** 60% — at `/hw/human_review` (33%), `/vgr/pick_up_and_transport` failure (33%), `/hbw/unload` failure (33%)

### WF_103 (13.2%) — 13 steps (no complete cases)
`/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` → `/ov/burn` → `/ov/temper` → `/wt/pick_up_and_transport` → `/mm/mill` → `/mm/deburr` → `/sm/transport` → `/pm/punch_recesses` → `/vgr/pick_up_and_transport` → `/hw/human_review`

**Early exits:** 100% — at `/hw/human_review` (80%) or `/ov/burn` (20%)

### WF_104 (13.2%) — 19 steps (longest)
`/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket` → `/ov/burn` → `/wt/pick_up_and_transport` → `/mm/mill` → `/sm/sort` → `/vgr/pick_up_and_transport` → `/vgr/pick_up_and_transport` → `/wt/pick_up_and_transport` → `/mm/deburr` → `/sm/transport` → `/pm/punch_gill` → `/vgr/pick_up_and_transport` → `/hw/human_review` → `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store`

**Early exits:** 60% — at `/hw/human_review` (33%), `/ov/burn` (33%), `/hbw/unload` failure (33%)

### WF_105 (10.5%) — 14 steps
`/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` → `/ov/burn` → `/wt/pick_up_and_transport` → `/mm/deburr` → `/sm/sort` → `/vgr/pick_up_and_transport` → `/hw/human_review` → `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store`

**Early exits:** 50% — at `/sm/sort` (100% of exits)

### WF_108 (7.9%) — 15 steps
`/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket` → `/ov/burn` → `/wt/pick_up_and_transport` → `/mm/drill` → `/mm/deburr` → `/sm/sort` → `/vgr/pick_up_and_transport` → `/vgr/pick_up_and_transport` → `/hw/human_review` → `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/vgr/pick_up_and_transport` → `/hbw/store`

**Early exits:** 33.3% — at `/hw/human_review` (100% of exits)

### WF_109 (10.5%) — 13 steps (no complete cases)
`/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` → `/ov/burn` → `/ov/temper` → `/wt/pick_up_and_transport` → `/mm/mill` → `/mm/deburr` → `/sm/transport` → `/pm/punch_ribbing` → `/vgr/pick_up_and_transport` → `/hw/human_review`

**Early exits:** 100% — at `/hw/human_review` (100% of exits)

### WF_1106 (10.5%) — 14 steps
`/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket` → `/ov/burn` → `/wt/pick_up_and_transport` → `/mm/mill` → `/sm/transport` → `/dm/cylindrical_drill` → `/vgr/pick_up_and_transport` → `/hw/human_review` → `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/vgr/pick_up_and_transport` → `/hbw/store`

**Early exits:** 50% — at `/hw/human_review` (50%) or `/dm/cylindrical_drill` (50%)

### WF_1107 (5.3%) — 15 steps
`/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` → `/ov/burn` → `/wt/pick_up_and_transport` → `/mm/transport_from_to` → `/sm/transport` → `/pm/punch_ribbing` → `/vgr/pick_up_and_transport` → `/hw/human_review` → `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/vgr/pick_up_and_transport` → `/hbw/store`

**Early exits:** 0% — all cases complete

## Concurrency Pairs

5 activity pairs where the next step starts before the previous completes:

| Previous | Next | Overlap Count | Mean Overlap (s) |
|---|---|---|---|
| `/hbw/store_empty_bucket` | `/ov/burn` | 12 | 34.5 |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 11 | 25.3 |
| `/hbw/get_empty_bucket` | `/vgr/pick_up_and_transport` | 6 | 31.4 |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 5 | 20.7 |
| `/hbw/store_empty_bucket` | `/wt/pick_up_and_transport` | 3 | 21.7 |
