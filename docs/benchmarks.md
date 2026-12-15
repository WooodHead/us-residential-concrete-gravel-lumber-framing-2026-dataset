# 2026 U.S. Residential Material Benchmarks & Worked Scenarios

This document holds the full reference tables behind the CSV and JSON files in [`data/`](../data/). Every figure is checked by `python3 scripts/buildquote_cli.py --self-test`.

---

## 1. Concrete Bag Yields & Ready-Mix Break-Even

Standard packaged dry-mix yields per cubic yard (`27.0 cu ft`, wet weight `~4,050 lb`):

- **40 lb bag** (`0.30 cu ft`): `90 bags/yd³` (`$382.50/yd³` at `$4.25/bag`)
- **50 lb fast-set post bag** (`0.375 cu ft`): `72 bags/yd³` (`$468.00/yd³` at `$6.50/bag`)
- **60 lb bag** (`0.45 cu ft`): `60 bags/yd³` (`$327.00/yd³` at `$5.45/bag`)
- **80 lb bag** (`0.60 cu ft`): `45 bags/yd³` (`$303.75/yd³` at `$6.75/bag`)

Ready-mix baseline: `$168/yd³` (4,000 PSI) plus `$225` short-load fee under `5 yd³`.

| Order Volume (`yd³`) | 80 lb Bags | Bag Material Cost | Ready-Mix Delivered | Ready-Mix Savings | 4" Slab Area (`sq ft`) |
| ---: | ---: | ---: | ---: | ---: | ---: |
| `0.50` | 23 | `$155.25` | `$309.00` | `-$153.75` (bags) | `40.5` |
| `1.00` | 45 | `$303.75` | `$393.00` | `-$89.25` (bags) | `81.0` |
| `1.50` | 68 | `$459.00` | `$477.00` | `-$18.00` (break-even) | `121.5` |
| `2.00` | 90 | `$607.50` | `$561.00` | `+$46.50` (ready-mix) | `162.0` |
| `3.00` | 135 | `$911.25` | `$729.00` | `+$182.25` (ready-mix) | `243.0` |
| `5.00` | 225 | `$1,518.75` | `$840.00` | `+$678.75` (ready-mix) | `405.0` |
| `10.00` | 450 | `$3,037.50` | `$1,680.00` | `+$1,357.50` (ready-mix) | `810.0` |

**Regional price multipliers (2026):** South `0.92x`, Midwest `0.98x`, Mountain West `1.03x`, Northeast Coastal `1.23x`, Pacific Coast `1.27x`. Line pumps average `$750`; boom pumps average `$1,350`.

---

## 2. Bulk Aggregate, Gravel, Sand & Mulch Densities

| Material | Tons / `yd³` | `lb / ft³` | Waste / Compaction | Avg `$/ton` | Coverage @ 4" (`sq ft/ton`) |
| --- | ---: | ---: | ---: | ---: | ---: |
| `#57` Crushed Gravel | `1.40` | `103.7` | `15%` | `$48` | `57.9` |
| Crusher Run (`#21A`) | `1.45` | `107.4` | `15%` | `$44` | `55.9` |
| Pea Gravel (`3/8 in`) | `1.35` | `100.0` | `10%` | `$54` | `60.0` |
| Decomposed Granite | `1.50` | `111.1` | `15%` | `$62` | `54.0` |
| Hot-Mix Asphalt | `2.02` | `149.6` | `10%` | `$118` | `40.1` |
| Washed Concrete Sand | `1.35` | `100.0` | `10%` | `$44` | `60.0` |
| Screened Topsoil | `1.15` | `85.2` | `12%` | `$38` | `70.4` |
| Hardwood Mulch | `0.40` | `29.6` | `10%` | `$95` | `202.5` |
| River Rock (`1–3 in`) | `1.38` | `102.2` | `10%` | `$78` | `58.7` |
| Bank-Run Fill Sand | `1.30` | `96.3` | `12%` | `$34` | `62.3` |

---

## 3. Worked Contractor Takeoff Scenarios

| Scenario | Primary Quantity | Primary Cost | Alternative Cost | Key Takeaway |
| --- | --- | ---: | ---: | --- |
| `20×20` 4" Workshop Slab | `5.43 yd³` (billed `5.50`) | `$924.00` | `$1,653.75` (245 bags) | Ready-mix saves `$729.75` |
| `24×24` 6" Garage Slab | `11.52 yd³` (2 trucks) | `$2,138.50` | `$3,503.25` (519 bags) | Ready-mix saves `$1,364.75` |
| `12×16` Backyard Patio | `2.61 yd³` (+ `$225` fee) | `$687.00` | `$796.50` (118 bags) | Ready-mix still saves `$109.50` |
| 4-Step Porch Stairs | `61 × 80 lb` bags | `$411.75` | `$477.00` (short-load) | Bags win under `1.5 yd³` |
| 6× Frost Piers (`12"×42"`) | `31 × 80 lb` bags | `$209.25` | `$351.00` (short-load) | Bags save `$141.75` |
| `24×12` `#57` Gravel Apron | `5.72 tons` (`4.09 yd³`) | `$399.77` | `$1,314.95` (221 bags) | Bulk dump saves `$915.18` |
| `50×12` `#57` Driveway | `11.93 tons` (`8.52 yd³`) | `$707.44` | `$2,737.00` (460 bags) | Haul amortizes to `$59.32/ton` |
| `12×16` Composite Deck | 17 joists, 58 boards | `$3,370.50` | `$1,788.50` (16" wood) | 12" OC + composite adds `$1,582` |
| `20×12` Treated Deck | 16 joists, 58 boards | `$1,980.00` | `$2,260.00` (freestanding) | 2nd beam line adds `$280` |
| `120 ft` Privacy Fence | 17 posts, 275 pickets | `$1,807.50` | `$2,065.00` (6 ft OC) | 6 ft spacing adds `$257.50` |
| 2-Room Drywall & Paint | `45 × 4×8` sheets | `$1,369.50` | `$1,347.00` (`4×12`) | `4×12` cuts butt joints `33%` |
| `2,200 ft²` 6/12 Roof | 25 squares (75 bundles) | `$4,495.00` | `$4,630.00` (15% hip) | 6/12 pitch factor = `1.1180x` |
| `16 ft` Beam Check | `W10×22` (`L/753`) | `$720.00` | `$672.00` (3-ply LVL) | 2-ply `11.875"` LVL fails (`L/219`) |
