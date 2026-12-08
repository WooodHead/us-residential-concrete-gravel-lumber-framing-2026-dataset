# 2026 U.S. Residential Concrete, Gravel, Lumber & Framing Material Takeoff Dataset

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3](https://img.shields.io/badge/Python-3.9%2B%20Zero--Dependency-green.svg)](scripts/buildquote_cli.py)
[![Data Format](https://img.shields.io/badge/Format-CSV%20%2B%20JSON-orange.svg)](data/)

An open, MIT-licensed 2026 engineering and cost-estimating benchmark repository for U.S. residential construction, site flatwork, bulk aggregates, structural framing, and remodeling material takeoffs.

Every table in [`data/`](data/) and every equation in [`scripts/buildquote_cli.py`](scripts/buildquote_cli.py) matches the deterministic calculation engines behind [**BuildQuote Studio**](https://buildquote.windseed.app/) and the [**2026 U.S. Residential Material Costs, Waste Factors & Contractor Margin Research Report**](https://buildquote.windseed.app/guides/us-residential-construction-material-costs-2026-research-report).

---

## Repository Contents

| File Pair (`CSV` + `JSON`) | Records | Scope |
| --- | ---: | --- |
| [`data/concrete_mix_yield_and_readymix_breakeven_2026.csv`](data/concrete_mix_yield_and_readymix_breakeven_2026.csv) ([JSON](data/concrete_mix_yield_and_readymix_breakeven_2026.json)) | 12 volume tiers | 40 / 50 / 60 / 80 lb dry-mix concrete bag yields per cubic yard, `$168/yd³` 4,000 PSI ready-mix vs. bagged break-even, `<5 yd³` `$225` short-load surcharges, `$750` line-pump & `$1,350` boom-pump fees, 5 U.S. regional indexes, and `#4` rebar grid factors (`18"` vs. `16"` OC). |
| [`data/bulk_aggregate_gravel_mulch_density_2026.csv`](data/bulk_aggregate_gravel_mulch_density_2026.csv) ([JSON](data/bulk_aggregate_gravel_mulch_density_2026.json)) | 10 materials | Bulk density (`tons/yd³`, `lb/ft³`, `kg/m³`), vibratory compaction/waste multipliers (`10%–15%`), coverage at 2" and 4" depths, retail bag equivalents, and 14-ton dump truck economics across `#57` crushed gravel, crusher run, pea gravel, decomposed granite, hot-mix asphalt, washed sand, topsoil, hardwood mulch, river rock, and fill sand. |
| [`data/residential_framing_deck_fence_drywall_roofing_paint_2026.csv`](data/residential_framing_deck_fence_drywall_roofing_paint_2026.csv) ([JSON](data/residential_framing_deck_fence_drywall_roofing_paint_2026.json)) | 18 trade specs | IRC R507.6 deck joist spacing (`12"` / `16"` / `24"` OC) & cantilever limits, A992 steel vs. 2.0E LVL beam stiffness (`Ix`, `Sx`, `E`, `Fb`), privacy fence lumber, `4×8` vs. `4×12` drywall sheets & taping consumables, acrylic paint/primer coverage, pattern-adjusted LVP/tile waste (`10%–20%`), and architectural asphalt shingle squares (`3 bundles/square`). |
| [`data/worked_residential_takeoff_scenarios_2026.csv`](data/worked_residential_takeoff_scenarios_2026.csv) ([JSON](data/worked_residential_takeoff_scenarios_2026.json)) | 13 worked jobs | Reproducible residential contractor takeoffs: `20×20` 4" workshop slab, `24×24` 6" heavy garage floor, `12×16` short-load patio break-even, 4-step porch stairs, 6× frost-depth footing piers, `24×12` & `50×12` `#57` gravel driveways, `12×16` composite deck (`12"` OC), `20×12` wood deck (`16"` OC), `120 ft` privacy fence, 2-room drywall/paint, `2,200 sq ft` 6/12 gable roof, and `16 ft` A992 `W10×22` vs. 2.0E LVL beam check. |
| [`scripts/buildquote_cli.py`](scripts/buildquote_cli.py) | Zero dependencies | Python 3 CLI implementing every takeoff formula plus a 181-assertion `--self-test` suite verifying all CSV and JSON rows. |

---

## Key 2026 Benchmark Tables

### 1. Concrete Bag Yields & Ready-Mix vs. Bagged Break-Even (`$168/yd³` + `$225` Short-Load `< 5 yd³`)

Standard packaged dry-mix yields per cubic yard (`27.0 cu ft`, wet weight `~4,050 lb = 2.025 US tons`):
- **40 lb bag** (`0.30 cu ft`): `90 bags/yd³` (`$382.50/yd³` @ `$4.25/bag`)
- **50 lb fast-set post bag** (`0.375 cu ft`): `72 bags/yd³` (`$468.00/yd³` @ `$6.50/bag`)
- **60 lb bag** (`0.45 cu ft`): `60 bags/yd³` (`$327.00/yd³` @ `$5.45/bag`)
- **80 lb bag** (`0.60 cu ft`): `45 bags/yd³` (`$303.75/yd³` @ `$6.75/bag`)

| Order Vol (`yd³`) | 80 lb Bags | 60 lb Bags | 80 lb Bag Material | Ready-Mix Delivered (`$168/yd³` + Short-Load) | Ready-Mix + Line Pump (`+$750`) | Ready-Mix Savings vs. 80 lb Bags | 4" Slab Area (`sq ft`) | `#4` Rebar (`18"` OC) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `0.50` | 23 | 30 | `$155.25` | `$309.00` | `$1,059.00` | `-$153.75` (bags win) | `40.5` | `59 lin ft` |
| `1.00` | 45 | 60 | `$303.75` | `$393.00` | `$1,143.00` | `-$89.25` (bags win) | `81.0` | `118 lin ft` |
| `1.50` | 68 | 90 | `$459.00` | `$477.00` | `$1,227.00` | `-$18.00` (break-even zone) | `121.5` | `177 lin ft` |
| `2.00` | 90 | 120 | `$607.50` | `$561.00` | `$1,311.00` | `+$46.50` (truck wins) | `162.0` | `235 lin ft` |
| `2.50` | 113 | 150 | `$762.75` | `$645.00` | `$1,395.00` | `+$117.75` (truck wins) | `202.5` | `294 lin ft` |
| `3.00` | 135 | 180 | `$911.25` | `$729.00` | `$1,479.00` | `+$182.25` (truck wins) | `243.0` | `353 lin ft` |
| `5.00` | 225 | 300 | `$1,518.75` | `$840.00` (`$0` short-load) | `$1,590.00` | `+$678.75` (truck wins) | `405.0` | `588 lin ft` |
| `10.00` | 450 | 600 | `$3,037.50` | `$1,680.00` (1 full drum) | `$2,430.00` | `+$1,357.50` (truck wins) | `810.0` | `1,175 lin ft` |

> **Regional Multipliers (2026):** South/Sunbelt `0.92x` (`$155–$172/yd³`), Midwest `0.98x` (`$162–$180/yd³`), Mountain West `1.03x` (`$168–$188/yd³`), Northeast Coastal `1.23x` (`$182–$215/yd³`), Pacific Coast `1.27x` (`$188–$225/yd³`). Boom pumps add `$1,100–$1,650/day` (`$1,350` national avg); standby truck wait fees run `~$2.50/min` past `5–7 min/yd³`.

---

### 2. Bulk Aggregate, Gravel, Sand, Topsoil & Mulch Density Conversions

| Material | Density (`tons/yd³`) | Density (`lb/ft³`) | Compaction / Waste | 2026 Avg (`$/ton`) | Equiv. (`$/yd³`) | Coverage @ 4" (`sq ft/ton`) | Bags per `yd³` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `#57` Crushed Gravel / Driveway Stone | `1.40` | `103.7` | `15%` | `$48` | `$67.20` | `57.9` | 54 (`0.5 ft³`) |
| Crusher Run / ABC Road Base (`#21A`) | `1.45` | `107.4` | `15%` | `$44` | `$63.80` | `55.9` | 54 (`0.5 ft³`) |
| Pea Gravel (`3/8 in`) | `1.35` | `100.0` | `10%` | `$54` | `$72.90` | `60.0` | 54 (`0.5 ft³`) |
| Decomposed Granite (DG) | `1.50` | `111.1` | `15%` | `$62` | `$93.00` | `54.0` | 54 (`0.5 ft³`) |
| Hot-Mix Asphalt Paving | `2.02` | `149.6` | `10%` | `$118` | `$238.36` | `40.1` | 60 (`0.45 ft³`) |
| Washed Concrete / Paver Leveling Sand | `1.35` | `100.0` | `10%` | `$44` | `$59.40` | `60.0` | 54 (`0.5 ft³`) |
| Screened Topsoil / Fill Dirt | `1.15` | `85.2` | `12%` | `$38` | `$43.70` | `70.4` | 27 (`1.0 ft³`) |
| Shredded Hardwood Mulch | `0.40` | `29.6` | `10%` | `$95` | `$38.00` | `202.5` | 14 (`2.0 ft³`) |
| Decorative River Rock (`1–3 in`) | `1.38` | `102.2` | `10%` | `$78` | `$107.64` | `58.7` | 54 (`0.5 ft³`) |
| Bank-Run Fill Sand | `1.30` | `96.3` | `12%` | `$34` | `$44.20` | `62.3` | 54 (`0.5 ft³`) |

---

### 3. Worked Residential Contractor Takeoff Highlights (13 Reproducible Scenarios)

| Scenario | Primary Quantity | Primary Cost | Alternative Cost | Key Finding |
| --- | --- | ---: | ---: | --- |
| `20×20` 4" Garage/Workshop Slab | `5.43 yd³` (billed `5.50 yd³`) | `$924.00` | `$1,653.75` (245 bags) | Ready-mix saves **`$729.75`** and pours monolithically |
| `24×24` 6" Heavy 2-Car Garage Slab | `11.52 yd³` (2 trucks, 45 rebar sticks) | `$2,138.50` | `$3,503.25` (519 bags) | Requires 2 staggered 10 `yd³` drums; saves **`$1,364.75`** |
| `12×16` Backyard Patio Slab | `2.61 yd³` (billed `2.75 yd³` + `$225` fee) | `$687.00` | `$796.50` (118 bags) | Ready-mix still wins by **`$109.50`** despite short-load |
| 4-Step Solid Concrete Porch Stairs | `61 × 80 lb` bags (`1.34 yd³`) | `$411.75` | `$477.00` (short-load) | Bagged mix wins by **`$65.25`** under `1.5 yd³` |
| 6× Frost-Depth Piers (`12"×42"`) | `31 × 80 lb` bags (`0.67 yd³`) | `$209.25` | `$351.00` (short-load) | Bagged mix saves **`$141.75`**; verify 1,500 psf soil pad |
| `24×12` `#57` Gravel Apron (`4"`) | `5.72 US tons` (`4.09 yd³`, 1 load) | `$399.77` | `$1,314.95` (221 bags) | Bulk dump saves **`$915.18`** (`$69.84/ton` delivered) |
| `50×12` `#57` Gravel Driveway (`4"`) | `11.93 US tons` (`8.52 yd³`, 1 load) | `$707.44` | `$2,737.00` (460 bags) | Amortizing `$135` haul cuts landed rate to **`$59.32/ton`** |
| `12×16` Composite Deck (`12"` OC) | 17 joists, 58 boards, 3 piers, 896 screws | `$3,370.50` | `$1,788.50` (16" wood) | 12" OC framing adds `$132`; composite adds `$1,450` |
| `20×12` Treated Wood Deck (`16"` OC) | 16 joists, 58 boards, 4 piers, 840 screws | `$1,980.00` | `$2,260.00` (freestanding) | Freestanding 2nd beam line adds **`+$280.00`** |
| `120 ft` Privacy Fence (`6 ft`, 1 gate) | 17 posts, 45 rails, 275 pickets, 34 bags | `$1,807.50` | `$2,065.00` (`6 ft` OC) | `6 ft` wind-zone spacing adds **`+$257.50`** |
| 2-Room Drywall & Paint (`1,305 ft²`) | `45 × 4×8` sheets, 8 gal paint, 5 gal primer | `$1,369.50` | `$1,347.00` (`30 × 4×12`) | `4×12` sheets save `$22.50` and cut butt joints by `33%` |
| `2,200 ft²` 6/12 Gable Roof | 25 squares (`75` bundles) + underlayment | `$4,495.00` | `$4,630.00` (15% hip) | `1.1180x` 6/12 pitch factor adds 3 squares vs. flat footprint |
| `16 ft` Beam Check (`W10×22` vs. LVL) | `W10×22` PASS (`L/753`, `34.3%` bending) | `$720.00` | `$672.00` (`3-ply 14"` LVL) | `2-ply 11.875"` LVL FAILS (`L/219`); PE stamp required |

---

## Quickstart (Zero-Dependency Python 3 CLI)

No packages or virtual environments required—standard library Python 3 only:

```bash
# Run full 181-assertion verification suite across all 4 CSV and 4 JSON files
python3 scripts/buildquote_cli.py --self-test

# 20x20 ft 4-inch concrete slab takeoff
python3 scripts/buildquote_cli.py concrete --shape slab --length 20 --width 20 --thickness 4 --waste 10

# 50x12 ft #57 crushed gravel driveway (4 in compacted, 15% compaction allowance)
python3 scripts/buildquote_cli.py gravel --material crushed-gravel --length 50 --width 12 --depth 4 --waste 15

# 16 ft simply-supported beam elastic check (450 plf uniform + 1,200 lb point load, L/360)
python3 scripts/buildquote_cli.py beam --span 16 --uniform 450 --point 1200 --section w10x22

# 12x16 ft composite deck framing at 12 in OC
python3 scripts/buildquote_cli.py deck --length 16 --width 12 --joist-spacing 12 --board-price 44

# 2,200 sq ft sloped 6/12 gable roof shingle takeoff
python3 scripts/buildquote_cli.py roof --footprint 1968 --pitch 6 --waste 10
```

---

## Interactive Calculators & Companion Property Tools

- [**BuildQuote Studio**](https://buildquote.windseed.app/) — Local-first residential construction material takeoff suite with live 3D cross-section SVG schematics and printable A4 bid sheets (no account signup required).
  - [2026 U.S. Residential Material Costs, Waste Factors & Contractor Margin Research Report](https://buildquote.windseed.app/guides/us-residential-construction-material-costs-2026-research-report)
  - [Residential Deck Joist Span, Beam & Frost-Depth Footing Code Sizing Guide](https://buildquote.windseed.app/guides/residential-deck-joist-beam-footing-code-sizing-guide)
  - [Concrete & Gravel Takeoff Calculator](https://buildquote.windseed.app/tools/concrete-gravel-takeoff) | [Gravel, Mulch & Asphalt Tonnage Tool](https://buildquote.windseed.app/tools/concrete-gravel-takeoff/gravel-mulch)
  - [Steel/LVL Beam L/360 & Deck/Fence Lumber Takeoff](https://buildquote.windseed.app/tools/steel-beam-deck-lumber)
  - [Multi-Room Paint, Drywall & Diagonal Flooring Estimator](https://buildquote.windseed.app/tools/paint-drywall-flooring-estimator)
- [**CloseCost Studio**](https://closecost.windseed.app/) — U.S. 50-state homebuyer closing costs, transfer taxes, title insurance & cash-to-close calculator for acquisition-plus-remodel budgeting.
- [**RentalROI Studio**](https://rentalroi.windseed.app/) — Rental property cap rate, BRRRR rehab payback, cash-on-cash yield & DSCR underwriting suite.
- [**WindSeed Web Tools Directory**](https://windseed.app/web-tools) — Complete catalog of browser-local calculators for construction, real estate, tax, and operations.

---

## Authoritative Technical & Government References

1. **Portland Cement Association (PCA)** — [Cement & Concrete Basics](https://www.cement.org/) and [Concrete Aggregates Specifications](https://www.cement.org/cement-concrete/concrete-materials/aggregates)
2. **National Ready Mixed Concrete Association (NRMCA)** — [Ready-Mixed Concrete Industry Resources & Technical Standards](https://www.nrmca.org/)
3. **American Concrete Institute (ACI)** — [Concrete Floors and Slabs Technical Topics](https://www.concrete.org/topicsinconcrete/topicdetail/concrete%20floors%20and%20slabs)
4. **International Code Council (ICC)** — [2024 International Residential Code (IRC)](https://codes.iccsafe.org/content/IRC2024P1) (Sections R301.7, R401.4, R403.1.4.1, R507, R702.3, R905)
5. **American Wood Council (AWC)** — [DCA 6: Prescriptive Residential Wood Deck Construction Guide](https://awc.org/publications/dca-6-prescriptive-residential-wood-deck-construction-guide/)
6. **USDA Forest Products Laboratory** — [*Wood Handbook: Wood as an Engineering Material* (FPL-GTR-282)](https://research.fs.usda.gov/treesearch/62200)
7. **U.S. Geological Survey (USGS)** — [Cement Statistics & Information](https://www.usgs.gov/centers/national-minerals-information-center/cement-statistics-and-information) and [Crushed Stone Statistics & Information](https://www.usgs.gov/centers/national-minerals-information-center/crushed-stone-statistics-and-information)
8. **U.S. Census Bureau** — [Monthly Construction Spending (C30)](https://www.census.gov/construction/c30/c30index.html) and [Construction Price Indexes](https://www.census.gov/construction/cpi/index.html)
9. **U.S. Environmental Protection Agency (EPA)** — [Sustainable Management of Construction and Demolition Materials](https://www.epa.gov/smm/sustainable-management-construction-and-demolition-materials)
10. **American Institute of Steel Construction (AISC)** — [Steel Construction Manual Resources](https://www.aisc.org/publications/steel-construction-manual-resources/)
11. **Asphalt Roofing Manufacturers Association (ARMA)** — [Asphalt Roofing Technical Resources](https://www.asphaltroofing.org/)
12. **U.S. Department of Housing and Urban Development (HUD)** — [Residential Structural Design Guide](https://www.huduser.gov/portal/publications/destech/resid.html)

---

## Disclaimer & License

All datasets and Python calculations are provided under the [MIT License](LICENSE) for preliminary material estimating, cost benchmarking, and educational analysis. Structural beam spans, footing pads, frost depths, and ledger fasteners must always be verified against local building department amendments and stamped by a licensed Professional Engineer (PE) where required.
