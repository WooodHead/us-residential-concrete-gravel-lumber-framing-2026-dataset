# U.S. Residential Material Takeoff Dataset (2026)

MIT-licensed CSV and JSON reference datasets for residential construction estimating, paired with a zero-dependency Python 3 takeoff calculator and self-test suite.

Maintained as the open data companion to [BuildQuote Studio](https://buildquote.windseed.app/) and its [2026 U.S. Residential Material Costs Research Report](https://buildquote.windseed.app/guides/us-residential-construction-material-costs-2026-research-report).

---

## Repository Structure

```text
.
├── data/
│   ├── concrete_mix_yield_and_readymix_breakeven_2026.{csv,json}
│   ├── bulk_aggregate_gravel_mulch_density_2026.{csv,json}
│   ├── residential_framing_deck_fence_drywall_roofing_paint_2026.{csv,json}
│   └── worked_residential_takeoff_scenarios_2026.{csv,json}
├── docs/
│   └── benchmarks.md
├── scripts/
│   └── buildquote_cli.py
└── LICENSE
```

---

## Datasets Included

| File Pair (`CSV` + `JSON`) | Rows | Contents |
| --- | ---: | --- |
| `concrete_mix_yield_and_readymix_breakeven_2026` | 12 | Dry-mix bag yields (40–80 lb), ready-mix break-even, short-load fees, pump costs, and `#4` rebar factors |
| `bulk_aggregate_gravel_mulch_density_2026` | 10 | Loose-to-compacted density (`tons/yd³`, `lb/ft³`), waste factors, coverage at 2" and 4", and bulk pricing |
| `residential_framing_deck_fence_drywall_roofing_paint_2026` | 18 | IRC R507.6 deck joist spacing, steel vs. LVL beam properties, fence lumber, drywall, paint, flooring, and roofing |
| `worked_residential_takeoff_scenarios_2026` | 13 | Reproducible contractor job takeoffs for slabs, driveways, decks, fences, drywall, roofs, and beam checks |

Detailed reference tables and worked cost comparisons are kept in [docs/benchmarks.md](docs/benchmarks.md).

---

## Quickstart

Requires Python 3.9+ (standard library only, no external packages):

```bash
# Verify all 4 CSV and 4 JSON files (181 assertions)
python3 scripts/buildquote_cli.py --self-test

# Estimate a 20x20 ft, 4-inch concrete slab with 10% waste
python3 scripts/buildquote_cli.py concrete --shape slab --length 20 --width 20 --thickness 4 --waste 10

# Estimate a 50x12 ft, 4-inch #57 crushed gravel driveway
python3 scripts/buildquote_cli.py gravel --material crushed-gravel --length 50 --width 12 --depth 4 --waste 15
```

Additional CLI subcommands (`beam`, `deck`, `roof`) are built into [`scripts/buildquote_cli.py`](scripts/buildquote_cli.py).

---

## Interactive Web Calculators

- [BuildQuote Studio](https://buildquote.windseed.app/) — Browser-local takeoff calculators for concrete, gravel, beams, decks, drywall, and roofing.
- [Concrete & Gravel Calculator](https://buildquote.windseed.app/tools/concrete-gravel-takeoff) — Bag vs. ready-mix break-even and aggregate tonnage.
- [Steel/LVL Beam & Deck Takeoff](https://buildquote.windseed.app/tools/steel-beam-deck-lumber) — Elastic deflection checks and deck framing counts.

---

## Disclaimer & License

Released under the [MIT License](LICENSE) for preliminary material estimating and educational use.

Always verify structural beam spans, footing pads, frost depths, and ledger connections against local building codes and obtain a licensed Professional Engineer (PE) stamp where required.

---

## Sources & Official References

1. Portland Cement Association (PCA) — [Cement & Concrete Basics](https://www.cement.org/)
2. National Ready Mixed Concrete Association (NRMCA) — [Technical Resources](https://www.nrmca.org/)
3. American Concrete Institute (ACI) — [Concrete Floors and Slabs](https://www.concrete.org/topicsinconcrete/topicdetail/concrete%20floors%20and%20slabs)
4. International Code Council (ICC) — [International Residential Code (IRC)](https://www.iccsafe.org/)
5. American Wood Council (AWC) — [DCA 6: Prescriptive Residential Wood Deck Construction Guide](https://awc.org/publications/dca-6-prescriptive-residential-wood-deck-construction-guide/)
6. USDA Forest Products Laboratory — [Wood Handbook (FPL-GTR-282)](https://research.fs.usda.gov/treesearch/62200)
7. National Institute of Standards and Technology (NIST) — [Applied Economics Office](https://www.nist.gov/el/applied-economics-office)
8. U.S. Census Bureau — [Monthly Construction Spending (C30)](https://www.census.gov/construction/c30/c30index.html)
9. U.S. Environmental Protection Agency (EPA) — [Construction and Demolition Materials](https://www.epa.gov/smm/sustainable-management-construction-and-demolition-materials)
10. Asphalt Roofing Manufacturers Association (ARMA) — [Technical Resources](https://www.asphaltroofing.org/)

---

## More Open Datasets & WindSeed All-Access Pro

- **[2026 Verified 500 Paid Micro-SaaS Database](https://windseed.app/niche-database?from=gh-concrete-dataset)** — Live pricing tiers, billing models & backlink signals (25-row free preview + CSV/JSON).
- **[2026 Verified 300 Paid Chrome Extensions & iOS Apps](https://windseed.app/app-niches-database?from=gh-concrete-dataset)** — Paid extensions & US paid iOS apps with 60 under-4.2★ opportunity gaps.
- **[WindSeed All-Access Pro ($19/mo or $74.25/yr)](https://windseed.app/pricing?from=gh-concrete-dataset)** — Unlocks Pro exports across 128 local web tools plus both 2026 CSV databases ($12 one-time standalone each).
