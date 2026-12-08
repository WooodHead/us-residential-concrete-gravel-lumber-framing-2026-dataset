#!/usr/bin/env python3
"""Zero-dependency 2026 U.S. Residential Construction Material Takeoff & Benchmark CLI.

Implements the exact deterministic formulas behind BuildQuote Studio
(https://buildquote.windseed.app/) covering:
  - Concrete volume, 40/50/60/80 lb bag yields, short-load/pump break-even, rebar grid
  - Bulk aggregate, gravel, sand, topsoil, mulch & hot-mix asphalt tonnage conversions
  - Simply-supported A992 steel & 2.0E LVL beam elastic bending and L/360 deflection checks
  - IRC R507 wood/composite deck framing, frost-depth footings, and privacy fence lumber
  - Multi-room drywall, joint compound, tape, primer, paint & pattern-adjusted flooring
  - Asphalt shingle roofing squares, pitch multipliers, underlayment & ridge cap takeoffs

Usage:
  python3 scripts/buildquote_cli.py --self-test
  python3 scripts/buildquote_cli.py concrete --shape slab --length 20 --width 20 --thickness 4
  python3 scripts/buildquote_cli.py gravel --material crushed-gravel --length 50 --width 12 --depth 4 --waste 15
  python3 scripts/buildquote_cli.py beam --span 16 --uniform 450 --point 1200 --section w10x22
  python3 scripts/buildquote_cli.py deck --length 20 --width 12 --joist-spacing 16
  python3 scripts/buildquote_cli.py fence --run 120 --height 6 --post-spacing 8 --gates 1
  python3 scripts/buildquote_cli.py roof --footprint 1968 --pitch 6 --waste 10
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

# Exact unit conversion & physical density constants
FT_PER_M = 3.280839895
IN_PER_CM = 0.3937007874
CUFT_PER_CUYD = 27.0
CUM_PER_CUYD = 0.764554858
CONCRETE_LBS_PER_CUFT = 150.0
US_TON_LBS = 2000.0
METRIC_TONNE_PER_LB = 0.00045359237
METRIC_TONNE_PER_US_TON = 0.90718474

# Packaged concrete dry-mix yields (cubic feet per bag)
BAG_YIELD_CUFT: Dict[int, float] = {
    40: 0.30,
    50: 0.375,
    60: 0.45,
    80: 0.60,
}

# National 2026 default concrete benchmarks
DEFAULT_READYMIX_USD_PER_YD3 = 168.0
DEFAULT_BAG80_USD = 6.75
DEFAULT_BAG60_USD = 5.45
DEFAULT_BAG50_USD = 6.50
DEFAULT_BAG40_USD = 4.25
DEFAULT_SHORT_LOAD_THRESHOLD_YD3 = 5.0
DEFAULT_SHORT_LOAD_FEE_USD = 225.0
DEFAULT_LINE_PUMP_USD = 750.0
DEFAULT_BOOM_PUMP_USD = 1350.0
DEFAULT_STANDBY_USD_PER_MIN = 2.50

# Bulk material density & 2026 national pricing specifications
BULK_MATERIALS: Dict[str, Dict[str, Any]] = {
    "crushed-gravel": {
        "name": "#57 Crushed Gravel / Driveway Stone",
        "tons_per_yd3": 1.40,
        "compaction_waste_pct": 15.0,
        "price_per_ton": 48.0,
        "bag_cuft": 0.50,
        "bag_label": "0.5 cu ft (50 lb) bags",
        "delivery_fee": 125.0,
        "truck_tons": 14.0,
    },
    "crusher-run": {
        "name": "Crusher Run / ABC Road Base (#21A)",
        "tons_per_yd3": 1.45,
        "compaction_waste_pct": 15.0,
        "price_per_ton": 44.0,
        "bag_cuft": 0.50,
        "bag_label": "0.5 cu ft (50 lb) bags",
        "delivery_fee": 125.0,
        "truck_tons": 14.0,
    },
    "pea-gravel": {
        "name": "Pea Gravel (3/8 in)",
        "tons_per_yd3": 1.35,
        "compaction_waste_pct": 10.0,
        "price_per_ton": 54.0,
        "bag_cuft": 0.50,
        "bag_label": "0.5 cu ft (50 lb) bags",
        "delivery_fee": 125.0,
        "truck_tons": 14.0,
    },
    "decomposed-granite": {
        "name": "Decomposed Granite (DG)",
        "tons_per_yd3": 1.50,
        "compaction_waste_pct": 15.0,
        "price_per_ton": 62.0,
        "bag_cuft": 0.50,
        "bag_label": "0.5 cu ft bags",
        "delivery_fee": 135.0,
        "truck_tons": 14.0,
    },
    "asphalt-hot-mix": {
        "name": "Hot-Mix Asphalt Paving",
        "tons_per_yd3": 2.02,
        "compaction_waste_pct": 10.0,
        "price_per_ton": 118.0,
        "bag_cuft": 0.45,
        "bag_label": "50 lb cold-patch bags",
        "delivery_fee": 175.0,
        "truck_tons": 16.0,
    },
    "masonry-sand": {
        "name": "Washed Concrete / Paver Leveling Sand",
        "tons_per_yd3": 1.35,
        "compaction_waste_pct": 10.0,
        "price_per_ton": 44.0,
        "bag_cuft": 0.50,
        "bag_label": "0.5 cu ft (50 lb) sand bags",
        "delivery_fee": 125.0,
        "truck_tons": 14.0,
    },
    "topsoil": {
        "name": "Screened Topsoil / Fill Dirt",
        "tons_per_yd3": 1.15,
        "compaction_waste_pct": 12.0,
        "price_per_ton": 38.0,
        "bag_cuft": 1.00,
        "bag_label": "1 cu ft (40 lb) soil bags",
        "delivery_fee": 125.0,
        "truck_tons": 14.0,
    },
    "hardwood-mulch": {
        "name": "Shredded Hardwood Mulch",
        "tons_per_yd3": 0.40,
        "compaction_waste_pct": 10.0,
        "price_per_ton": 95.0,
        "bag_cuft": 2.00,
        "bag_label": "2 cu ft mulch bags",
        "delivery_fee": 95.0,
        "truck_tons": 10.0,
    },
    "river-rock": {
        "name": "Decorative River Rock (1-3 in)",
        "tons_per_yd3": 1.38,
        "compaction_waste_pct": 10.0,
        "price_per_ton": 78.0,
        "bag_cuft": 0.50,
        "bag_label": "0.5 cu ft (50 lb) stone bags",
        "delivery_fee": 135.0,
        "truck_tons": 14.0,
    },
    "fill-sand": {
        "name": "Bank-Run Fill Sand / Sub-Base Sand",
        "tons_per_yd3": 1.30,
        "compaction_waste_pct": 12.0,
        "price_per_ton": 34.0,
        "bag_cuft": 0.50,
        "bag_label": "0.5 cu ft (50 lb) bags",
        "delivery_fee": 125.0,
        "truck_tons": 14.0,
    },
}

# Structural beam section properties (exact match to beam-deck-engine.ts)
BEAM_SECTIONS: Dict[str, Dict[str, Any]] = {
    "w8x18": {
        "label": "W8x18 A992 Structural Steel",
        "material": "steel",
        "depth_in": 8.14,
        "ix_in4": 61.9,
        "sx_in3": 15.2,
        "e_psi": 29_000_000,
        "allowable_fb_psi": 30_000,
        "weight_plf": 18.0,
        "cost_per_ft": 38.0,
    },
    "w8x24": {
        "label": "W8x24 A992 Structural Steel",
        "material": "steel",
        "depth_in": 7.93,
        "ix_in4": 82.7,
        "sx_in3": 20.9,
        "e_psi": 29_000_000,
        "allowable_fb_psi": 30_000,
        "weight_plf": 24.0,
        "cost_per_ft": 48.0,
    },
    "w10x22": {
        "label": "W10x22 A992 Structural Steel",
        "material": "steel",
        "depth_in": 10.17,
        "ix_in4": 118.0,
        "sx_in3": 23.2,
        "e_psi": 29_000_000,
        "allowable_fb_psi": 30_000,
        "weight_plf": 22.0,
        "cost_per_ft": 45.0,
    },
    "w10x33": {
        "label": "W10x33 A992 Structural Steel",
        "material": "steel",
        "depth_in": 9.73,
        "ix_in4": 171.0,
        "sx_in3": 35.0,
        "e_psi": 29_000_000,
        "allowable_fb_psi": 30_000,
        "weight_plf": 33.0,
        "cost_per_ft": 64.0,
    },
    "w12x26": {
        "label": "W12x26 A992 Structural Steel",
        "material": "steel",
        "depth_in": 12.22,
        "ix_in4": 204.0,
        "sx_in3": 33.4,
        "e_psi": 29_000_000,
        "allowable_fb_psi": 30_000,
        "weight_plf": 26.0,
        "cost_per_ft": 54.0,
    },
    "lvl-2ply-11875": {
        "label": '2-Ply 1.75x11.875" 2.0E LVL',
        "material": "lvl",
        "depth_in": 11.875,
        "ix_in4": 488.5,
        "sx_in3": 82.3,
        "e_psi": 2_000_000,
        "allowable_fb_psi": 2_600,
        "weight_plf": 11.2,
        "cost_per_ft": 24.0,
    },
    "lvl-3ply-14": {
        "label": '3-Ply 1.75x14" 2.0E LVL',
        "material": "lvl",
        "depth_in": 14.0,
        "ix_in4": 1200.5,
        "sx_in3": 171.5,
        "e_psi": 2_000_000,
        "allowable_fb_psi": 2_600,
        "weight_plf": 19.8,
        "cost_per_ft": 42.0,
    },
    "df-3ply-2x10": {
        "label": "3-Ply 2x10 Douglas Fir #2",
        "material": "timber",
        "depth_in": 9.25,
        "ix_in4": 296.9,
        "sx_in3": 64.2,
        "e_psi": 1_600_000,
        "allowable_fb_psi": 900,
        "weight_plf": 12.6,
        "cost_per_ft": 16.0,
    },
}

FLOOR_PATTERN_WASTE: Dict[str, float] = {
    "straight": 10.0,
    "staggered": 12.0,
    "diagonal": 15.0,
    "herringbone": 20.0,
}

DOOR_SQFT = 21.0
WINDOW_SQFT = 15.0


def calculate_concrete_takeoff(
    shape: str = "slab",
    length_ft: float = 20.0,
    width_ft: float = 16.0,
    thickness_in: float = 4.0,
    diameter_in: float = 12.0,
    height_ft: float = 4.0,
    quantity: int = 1,
    step_count: int = 4,
    step_run_in: float = 11.0,
    step_rise_in: float = 7.0,
    waste_pct: float = 10.0,
    price_per_yd3: float = DEFAULT_READYMIX_USD_PER_YD3,
    price_per_80lb_bag: float = DEFAULT_BAG80_USD,
    short_load_threshold_yd3: float = DEFAULT_SHORT_LOAD_THRESHOLD_YD3,
    short_load_fee_usd: float = DEFAULT_SHORT_LOAD_FEE_USD,
    truck_capacity_yd3: float = 10.0,
    rebar_factor_per_sqft: float = 1.45,
) -> Dict[str, Any]:
    qty = max(1, int(quantity))
    thick_ft = max(0.0, thickness_in) / 12.0

    if shape in ("slab", "footing"):
        single_cuft = max(0.0, length_ft) * max(0.0, width_ft) * thick_ft
        single_area_sqft = max(0.0, length_ft) * max(0.0, width_ft)
    elif shape == "column":
        radius_ft = max(0.0, diameter_in) / 24.0
        single_cuft = math.pi * radius_ft * radius_ft * max(0.0, height_ft)
        single_area_sqft = math.pi * radius_ft * radius_ft
    elif shape == "steps":
        steps = max(1, int(step_count))
        run_ft = max(0.0, step_run_in) / 12.0
        rise_ft = max(0.0, step_rise_in) / 12.0
        stairs_vol = sum(run_ft * (k * rise_ft) * max(0.0, width_ft) for k in range(1, steps + 1))
        base_depth_ft = max(thick_ft, 4.0 / 12.0)
        stairs_vol += steps * run_ft * max(0.0, width_ft) * base_depth_ft
        single_cuft = stairs_vol
        single_area_sqft = steps * run_ft * max(0.0, width_ft)
    else:
        raise ValueError(f"Unsupported concrete shape: {shape}")

    net_cuft = single_cuft * qty
    waste_mult = 1.0 + min(50.0, max(0.0, waste_pct)) / 100.0
    total_cuft = net_cuft * waste_mult
    net_yd3 = net_cuft / CUFT_PER_CUYD
    total_yd3 = total_cuft / CUFT_PER_CUYD
    net_m3 = net_yd3 * CUM_PER_CUYD
    total_m3 = total_yd3 * CUM_PER_CUYD

    weight_lbs = total_cuft * CONCRETE_LBS_PER_CUFT
    weight_us_tons = weight_lbs / US_TON_LBS
    weight_metric_tonnes = weight_lbs * METRIC_TONNE_PER_LB

    bags_80lb = math.ceil(total_cuft / BAG_YIELD_CUFT[80]) if total_cuft > 0 else 0
    bags_60lb = math.ceil(total_cuft / BAG_YIELD_CUFT[60]) if total_cuft > 0 else 0
    bags_50lb = math.ceil(total_cuft / BAG_YIELD_CUFT[50]) if total_cuft > 0 else 0
    bags_40lb = math.ceil(total_cuft / BAG_YIELD_CUFT[40]) if total_cuft > 0 else 0

    truck_loads = math.ceil(total_yd3 / max(1.0, truck_capacity_yd3)) if total_yd3 > 0 else 0
    billed_yd3 = math.ceil(total_yd3 * 4.0) / 4.0
    readymix_material_usd = billed_yd3 * price_per_yd3
    applied_short_load_usd = short_load_fee_usd if (0 < total_yd3 < short_load_threshold_yd3) else 0.0
    readymix_delivered_usd = readymix_material_usd + applied_short_load_usd
    bagged_80lb_usd = bags_80lb * price_per_80lb_bag

    surface_area_sqft = single_area_sqft * qty
    if shape in ("slab", "footing"):
        rebar_lin_ft = math.ceil(surface_area_sqft * rebar_factor_per_sqft)
    else:
        rebar_lin_ft = math.ceil(qty * max(0.0, height_ft) * 4.0)

    return {
        "shape": shape,
        "surface_area_sqft": round(surface_area_sqft, 2),
        "net_cuft": round(net_cuft, 2),
        "net_yd3": round(net_yd3, 2),
        "net_m3": round(net_m3, 2),
        "total_cuft": round(total_cuft, 2),
        "total_yd3": round(total_yd3, 2),
        "billed_yd3": round(billed_yd3, 2),
        "total_m3": round(total_m3, 2),
        "weight_lbs": round(weight_lbs, 1),
        "weight_us_tons": round(weight_us_tons, 2),
        "weight_metric_tonnes": round(weight_metric_tonnes, 2),
        "bags_80lb": bags_80lb,
        "bags_60lb": bags_60lb,
        "bags_50lb": bags_50lb,
        "bags_40lb": bags_40lb,
        "truck_loads": truck_loads,
        "readymix_material_usd": round(readymix_material_usd, 2),
        "short_load_fee_usd": round(applied_short_load_usd, 2),
        "readymix_delivered_usd": round(readymix_delivered_usd, 2),
        "bagged_80lb_usd": round(bagged_80lb_usd, 2),
        "rebar_lin_ft": rebar_lin_ft,
        "rebar_20ft_sticks": math.ceil(rebar_lin_ft / 20.0),
    }


def calculate_gravel_mulch(
    material_id: str,
    length_ft: float,
    width_ft: float,
    depth_in: float,
    waste_pct: float = 15.0,
    price_per_ton: float | None = None,
    delivery_fee: float | None = None,
    dump_truck_tons: float | None = None,
) -> Dict[str, Any]:
    if material_id not in BULK_MATERIALS:
        raise ValueError(f"Unknown bulk material: {material_id}")
    spec = BULK_MATERIALS[material_id]
    p_ton = spec["price_per_ton"] if price_per_ton is None else price_per_ton
    d_fee = spec["delivery_fee"] if delivery_fee is None else delivery_fee
    cap_tons = spec["truck_tons"] if dump_truck_tons is None else dump_truck_tons

    area_sqft = max(0.0, length_ft) * max(0.0, width_ft)
    net_cuft = area_sqft * (max(0.0, depth_in) / 12.0)
    waste_mult = 1.0 + min(50.0, max(0.0, waste_pct)) / 100.0
    total_cuft = net_cuft * waste_mult
    net_yd3 = net_cuft / CUFT_PER_CUYD
    total_yd3 = total_cuft / CUFT_PER_CUYD
    total_m3 = total_yd3 * CUM_PER_CUYD

    total_us_tons = total_yd3 * spec["tons_per_yd3"]
    total_metric_tonnes = total_us_tons * METRIC_TONNE_PER_US_TON
    bag_count = math.ceil(total_cuft / spec["bag_cuft"]) if total_cuft > 0 else 0
    dump_loads = math.ceil(total_us_tons / max(1.0, cap_tons)) if total_us_tons > 0 else 0
    material_usd = total_us_tons * p_ton
    delivered_usd = material_usd + d_fee * max(1, dump_loads)
    effective_usd_per_ton = delivered_usd / total_us_tons if total_us_tons > 0 else 0.0

    return {
        "material_id": material_id,
        "material_name": spec["name"],
        "tons_per_yd3": spec["tons_per_yd3"],
        "area_sqft": round(area_sqft, 1),
        "net_yd3": round(net_yd3, 2),
        "total_yd3": round(total_yd3, 2),
        "total_m3": round(total_m3, 2),
        "total_cuft": round(total_cuft, 2),
        "total_us_tons": round(total_us_tons, 2),
        "total_metric_tonnes": round(total_metric_tonnes, 2),
        "bag_count": bag_count,
        "dump_truck_loads": dump_loads,
        "material_usd": round(material_usd, 2),
        "delivered_usd": round(delivered_usd, 2),
        "effective_usd_per_ton": round(effective_usd_per_ton, 2),
    }


def calculate_simply_supported_beam(
    span_ft: float,
    uniform_load_plf: float,
    point_load_lbs: float = 0.0,
    section_id: str = "w10x22",
    deflection_limit: int = 360,
    include_self_weight: bool = True,
) -> Dict[str, Any]:
    if section_id not in BEAM_SECTIONS:
        raise ValueError(f"Unknown beam section: {section_id}")
    sec = BEAM_SECTIONS[section_id]
    span = max(2.0, span_ft)
    span_in = span * 12.0
    eff_w = max(0.0, uniform_load_plf) + (sec["weight_plf"] if include_self_weight else 0.0)
    p_lbs = max(0.0, point_load_lbs)

    reaction_lbs = (eff_w * span) / 2.0 + p_lbs / 2.0
    max_moment_lb_ft = (eff_w * span * span) / 8.0 + (p_lbs * span) / 4.0
    max_moment_lb_in = max_moment_lb_ft * 12.0

    required_sx_in3 = max_moment_lb_in / sec["allowable_fb_psi"]
    bending_stress_psi = max_moment_lb_in / sec["sx_in3"]
    bending_util_pct = (bending_stress_psi / sec["allowable_fb_psi"]) * 100.0

    w_per_in = eff_w / 12.0
    ei = sec["e_psi"] * sec["ix_in4"]
    defl_uniform = (5.0 * w_per_in * (span_in ** 4)) / (384.0 * ei)
    defl_point = (p_lbs * (span_in ** 3)) / (48.0 * ei)
    max_defl_in = defl_uniform + defl_point
    allowable_defl_in = span_in / float(deflection_limit)
    defl_ratio_l = round(span_in / max_defl_in) if max_defl_in > 0.0001 else 9999
    defl_util_pct = (max_defl_in / allowable_defl_in) * 100.0

    passes_bending = bending_util_pct <= 100.0
    passes_defl = defl_util_pct <= 100.0

    return {
        "section_id": section_id,
        "section_label": sec["label"],
        "span_ft": span,
        "effective_uniform_plf": round(eff_w, 1),
        "reaction_lbs": round(reaction_lbs, 1),
        "max_moment_lb_ft": round(max_moment_lb_ft, 1),
        "required_sx_in3": round(required_sx_in3, 2),
        "bending_util_pct": round(bending_util_pct, 1),
        "max_deflection_in": round(max_defl_in, 4),
        "allowable_deflection_in": round(allowable_defl_in, 4),
        "deflection_ratio_l": defl_ratio_l,
        "deflection_util_pct": round(defl_util_pct, 1),
        "passes_bending": passes_bending,
        "passes_deflection": passes_defl,
        "passes_overall": passes_bending and passes_defl,
        "beam_weight_lbs": round(sec["weight_plf"] * span, 1),
        "estimated_beam_usd": round(sec["cost_per_ft"] * span, 2),
    }


def calculate_deck_takeoff(
    deck_length_ft: float = 20.0,
    deck_width_ft: float = 12.0,
    joist_spacing_in: int = 16,
    decking_board_width_in: float = 5.5,
    attached_ledger: bool = True,
    decking_board_price_usd: float = 19.0,
) -> Dict[str, Any]:
    """Exact match to calculateDeckFence (deck mode) in beam-deck-engine.ts."""
    deck_l = max(4.0, deck_length_ft)
    deck_w = max(4.0, deck_width_ft)
    area_sqft = deck_l * deck_w

    spacing_ft = joist_spacing_in / 12.0
    joist_count = math.ceil(deck_l / spacing_ft) + 1
    rim_boards = math.ceil((deck_l * 2.0 + deck_w * 2.0) / 12.0)
    beam_lines = 1 if attached_ledger else 2
    beam_boards = beam_lines * math.ceil((deck_l * 2.0) / 12.0)
    piers_per_line = math.ceil(deck_l / 8.0) + 1
    concrete_piers = piers_per_line * beam_lines

    board_pitch_ft = (max(3.0, decking_board_width_in) + 0.125) / 12.0
    rows_of_decking = math.ceil(deck_w / board_pitch_ft)
    boards_per_row = math.ceil(deck_l / 12.0)
    decking_boards = math.ceil(rows_of_decking * boards_per_row * 1.1)

    joist_hangers = joist_count * (1 if attached_ledger else 2)
    screws_count = math.ceil((area_sqft / 100.0) * 350.0 * (16.0 / float(joist_spacing_in))) if joist_spacing_in != 16 else math.ceil((area_sqft / 100.0) * 350.0)
    deck_est_usd = (
        joist_count * 22.0
        + rim_boards * 24.0
        + beam_boards * 28.0
        + decking_boards * decking_board_price_usd
        + concrete_piers * 32.0
        + joist_hangers * 2.5
        + math.ceil(screws_count / 350.0) * 34.0
    )

    return {
        "deck_area_sqft": round(area_sqft, 1),
        "joist_spacing_in": joist_spacing_in,
        "joist_count": joist_count,
        "rim_boards_12ft": rim_boards,
        "beam_boards_12ft": beam_boards,
        "decking_boards_12ft": decking_boards,
        "concrete_piers": concrete_piers,
        "joist_hangers": joist_hangers,
        "deck_screws_count": screws_count,
        "deck_material_usd": round(deck_est_usd, 2),
    }


def calculate_fence_takeoff(
    fence_run_ft: float = 120.0,
    fence_height_ft: int = 6,
    post_spacing_ft: int = 8,
    picket_width_in: float = 5.5,
    gate_count: int = 1,
) -> Dict[str, Any]:
    """Exact match to calculateDeckFence (fence mode) in beam-deck-engine.ts."""
    run_ft = max(8.0, fence_run_ft)
    bay_spacing = 6 if post_spacing_ft == 6 else 8
    bays = math.ceil(run_ft / bay_spacing)
    gates = max(0, int(gate_count))
    posts_4x4 = bays + 1 + gates
    rails_per_bay = 4 if fence_height_ft == 8 else 3
    rails_2x4 = bays * rails_per_bay
    picket_pitch_ft = max(3.0, picket_width_in) / 12.0
    pickets = math.ceil((run_ft / picket_pitch_ft) * 1.05)
    concrete_bags_50lb = posts_4x4 * 2

    fence_est_usd = (
        posts_4x4 * 16.0
        + rails_2x4 * 7.5
        + pickets * 3.4
        + concrete_bags_50lb * 6.5
        + gates * 42.0
    )

    return {
        "fence_run_ft": run_ft,
        "fence_height_ft": fence_height_ft,
        "post_spacing_ft": bay_spacing,
        "fence_posts_4x4": posts_4x4,
        "fence_rails_2x4": rails_2x4,
        "fence_pickets": pickets,
        "concrete_post_bags_50lb": concrete_bags_50lb,
        "gate_hardware_kits": gates,
        "fence_material_usd": round(fence_est_usd, 2),
    }


def calculate_paint_drywall(
    rooms: List[Dict[str, Any]],
    include_ceiling: bool = True,
    paint_coats: int = 2,
    primer_coats: int = 1,
    paint_sqft_per_gal: float = 350.0,
    primer_sqft_per_gal: float = 300.0,
    sheet_size: str = "4x8",
    drywall_waste_pct: float = 10.0,
    paint_price_per_gal: float = 44.0,
    primer_price_per_gal: float = 28.0,
    sheet_price: float = 15.5,
) -> Dict[str, Any]:
    """Exact match to calculatePaintDrywall in paint-drywall-engine.ts."""
    sheet_area = 48.0 if sheet_size == "4x12" else 32.0
    waste_mult = 1.0 + min(40.0, max(0.0, drywall_waste_pct)) / 100.0

    total_net_wall = 0.0
    total_ceiling = 0.0
    for r in rooms:
        l_ft, w_ft, h_ft = float(r["length_ft"]), float(r["width_ft"]), float(r["height_ft"])
        gross_wall = 2.0 * (l_ft + w_ft) * h_ft
        ded = min(gross_wall, int(r.get("doors", 0)) * DOOR_SQFT + int(r.get("windows", 0)) * WINDOW_SQFT)
        net_wall = max(0.0, gross_wall - ded)
        ceil_sqft = l_ft * w_ft if include_ceiling else 0.0
        total_net_wall += net_wall
        total_ceiling += ceil_sqft

    total_paintable = total_net_wall + total_ceiling
    paint_gal = math.ceil((total_paintable * paint_coats) / paint_sqft_per_gal) if total_paintable > 0 and paint_coats > 0 else 0
    primer_gal = math.ceil((total_paintable * primer_coats) / primer_sqft_per_gal) if total_paintable > 0 and primer_coats > 0 else 0
    drywall_sheets = math.ceil((total_paintable * waste_mult) / sheet_area) if total_paintable > 0 else 0

    compound_buckets = math.ceil(total_paintable / 500.0) if total_paintable > 0 else 0
    tape_rolls = math.ceil((total_paintable * 1.15) / 250.0) if total_paintable > 0 else 0
    screws = drywall_sheets * (48 if sheet_size == "4x12" else 32)
    screw_boxes = math.ceil(screws / 200.0) if screws > 0 else 0

    paint_usd = paint_gal * paint_price_per_gal + primer_gal * primer_price_per_gal
    drywall_usd = drywall_sheets * sheet_price + compound_buckets * 22.0 + tape_rolls * 6.0 + screw_boxes * 9.0

    return {
        "total_net_wall_sqft": round(total_net_wall, 1),
        "total_ceiling_sqft": round(total_ceiling, 1),
        "total_paintable_sqft": round(total_paintable, 1),
        "paint_gallons": paint_gal,
        "primer_gallons": primer_gal,
        "drywall_sheets": drywall_sheets,
        "joint_compound_buckets_5gal": compound_buckets,
        "tape_rolls_250ft": tape_rolls,
        "screw_boxes_1lb": screw_boxes,
        "paint_material_usd": round(paint_usd, 2),
        "drywall_material_usd": round(drywall_usd, 2),
        "total_material_usd": round(paint_usd + drywall_usd, 2),
    }


def calculate_roofing_takeoff(
    horizontal_footprint_sqft: float = 1968.0,
    pitch_rise_over_12: float = 6.0,
    waste_pct: float = 10.0,
    ridge_and_hip_lin_ft: float = 110.0,
    eave_and_valley_lin_ft: float = 180.0,
    bundle_price_usd: float = 45.0,
) -> Dict[str, Any]:
    """Standard U.S. architectural asphalt shingle takeoff (1 square = 100 sq ft = 3 bundles)."""
    pitch_multiplier = math.sqrt(1.0 + (pitch_rise_over_12 / 12.0) ** 2)
    sloped_area_sqft = horizontal_footprint_sqft * pitch_multiplier
    gross_area_sqft = sloped_area_sqft * (1.0 + waste_pct / 100.0)
    roofing_squares = math.ceil(gross_area_sqft / 100.0)
    shingle_bundles = roofing_squares * 3
    underlayment_rolls = math.ceil(gross_area_sqft / 1000.0)
    ice_water_rolls = math.ceil((eave_and_valley_lin_ft * 3.0) / 200.0)
    ridge_cap_bundles = math.ceil(ridge_and_hip_lin_ft / 33.0)
    nail_boxes_7200ct = math.ceil((roofing_squares * 320.0) / 7200.0)

    material_usd = (
        shingle_bundles * bundle_price_usd
        + underlayment_rolls * 115.0
        + ice_water_rolls * 135.0
        + ridge_cap_bundles * 65.0
        + nail_boxes_7200ct * 55.0
    )

    return {
        "pitch_rise_over_12": pitch_rise_over_12,
        "pitch_multiplier": round(pitch_multiplier, 4),
        "sloped_area_sqft": round(sloped_area_sqft, 1),
        "gross_area_sqft": round(gross_area_sqft, 1),
        "roofing_squares": roofing_squares,
        "shingle_bundles": shingle_bundles,
        "underlayment_rolls_10sq": underlayment_rolls,
        "ice_water_rolls_2sq": ice_water_rolls,
        "ridge_cap_bundles": ridge_cap_bundles,
        "nail_boxes": nail_boxes_7200ct,
        "roofing_material_usd": round(material_usd, 2),
    }


def run_self_test() -> int:
    """Validate formulas and cross-check every CSV/JSON dataset row."""
    repo_root = Path(__file__).resolve().parent.parent
    data_dir = repo_root / "data"
    passed = 0

    def check(cond: bool, msg: str) -> None:
        nonlocal passed
        if not cond:
            raise AssertionError(f"SELF-TEST FAILED: {msg}")
        passed += 1

    # 1. Verify exact bag yields per cubic yard (27 cu ft)
    check(round(CUFT_PER_CUYD / BAG_YIELD_CUFT[40]) == 90, "40 lb bags/yd3 == 90")
    check(round(CUFT_PER_CUYD / BAG_YIELD_CUFT[50]) == 72, "50 lb bags/yd3 == 72")
    check(round(CUFT_PER_CUYD / BAG_YIELD_CUFT[60]) == 60, "60 lb bags/yd3 == 60")
    check(round(CUFT_PER_CUYD / BAG_YIELD_CUFT[80]) == 45, "80 lb bags/yd3 == 45")

    # 2. Verify Concrete Dataset 1 CSV & JSON parity and exact formula values
    c_csv = data_dir / "concrete_mix_yield_and_readymix_breakeven_2026.csv"
    c_json = data_dir / "concrete_mix_yield_and_readymix_breakeven_2026.json"
    with c_csv.open(newline="", encoding="utf-8") as f:
        c_rows = list(csv.DictReader(f))
    c_doc = json.loads(c_json.read_text(encoding="utf-8"))
    check(len(c_rows) == 12 and len(c_doc["records"]) == 12, "Concrete breakeven has 12 rows in CSV & JSON")
    for idx, (row, jrow) in enumerate(zip(c_rows, c_doc["records"])):
        vol_yd3 = float(row["order_volume_yd3"])
        vol_cuft = vol_yd3 * CUFT_PER_CUYD
        billed = math.ceil(vol_yd3 * 4.0) / 4.0
        b80 = math.ceil(vol_cuft / 0.60)
        b60 = math.ceil(vol_cuft / 0.45)
        b50 = math.ceil(vol_cuft / 0.375)
        b40 = math.ceil(vol_cuft / 0.30)
        sl_fee = DEFAULT_SHORT_LOAD_FEE_USD if vol_yd3 < DEFAULT_SHORT_LOAD_THRESHOLD_YD3 else 0.0
        rm_deliv = round(billed * DEFAULT_READYMIX_USD_PER_YD3 + sl_fee, 2)
        bag80_cost = round(b80 * DEFAULT_BAG80_USD, 2)
        check(int(row["bags_80lb"]) == b80 == jrow["bags_80lb"], f"Row {idx} bags_80lb")
        check(int(row["bags_60lb"]) == b60 == jrow["bags_60lb"], f"Row {idx} bags_60lb")
        check(int(row["bags_50lb"]) == b50 == jrow["bags_50lb"], f"Row {idx} bags_50lb")
        check(int(row["bags_40lb"]) == b40 == jrow["bags_40lb"], f"Row {idx} bags_40lb")
        check(abs(float(row["readymix_delivered_usd"]) - rm_deliv) < 0.02, f"Row {idx} readymix_delivered_usd")
        check(abs(float(row["bagged_80lb_material_usd"]) - bag80_cost) < 0.02, f"Row {idx} bagged_80lb_material_usd")
        check(abs(float(row["readymix_delivered_usd"]) - float(jrow["readymix_delivered_usd"])) < 0.01, f"Row {idx} CSV/JSON match")

    # 3. Verify Bulk Aggregate Dataset 2 CSV & JSON
    g_csv = data_dir / "bulk_aggregate_gravel_mulch_density_2026.csv"
    g_json = data_dir / "bulk_aggregate_gravel_mulch_density_2026.json"
    with g_csv.open(newline="", encoding="utf-8") as f:
        g_rows = list(csv.DictReader(f))
    g_doc = json.loads(g_json.read_text(encoding="utf-8"))
    check(len(g_rows) == len(BULK_MATERIALS) == len(g_doc["records"]), "Bulk aggregate row count matches BULK_MATERIALS")
    for row, jrow in zip(g_rows, g_doc["records"]):
        mid = row["material_id"]
        spec = BULK_MATERIALS[mid]
        check(abs(float(row["tons_per_yd3"]) - spec["tons_per_yd3"]) < 1e-6, f"{mid} tons_per_yd3")
        expected_lbs_cuft = round((spec["tons_per_yd3"] * US_TON_LBS) / CUFT_PER_CUYD, 1)
        check(abs(float(row["lbs_per_cuft"]) - expected_lbs_cuft) < 0.2, f"{mid} lbs_per_cuft")
        expected_bags_yd3 = math.ceil(CUFT_PER_CUYD / spec["bag_cuft"])
        check(int(row["bags_per_yd3"]) == expected_bags_yd3 == jrow["bags_per_yd3"], f"{mid} bags_per_yd3")

    # 4. Verify Trade Coverage Dataset 3 CSV & JSON
    t_csv = data_dir / "residential_framing_deck_fence_drywall_roofing_paint_2026.csv"
    t_json = data_dir / "residential_framing_deck_fence_drywall_roofing_paint_2026.json"
    with t_csv.open(newline="", encoding="utf-8") as f:
        t_rows = list(csv.DictReader(f))
    t_doc = json.loads(t_json.read_text(encoding="utf-8"))
    check(len(t_rows) == 18 and len(t_doc["records"]) == 18, "Trade coverage dataset has 18 records in CSV & JSON")
    trades_present = {r["trade_category"] for r in t_rows}
    for req_trade in ("deck_framing", "structural_beam", "fence", "drywall", "paint", "flooring_tile", "roofing"):
        check(req_trade in trades_present, f"Trade category present: {req_trade}")

    # 5. Verify ALL 13 Worked Contractor Takeoff Scenarios in Dataset 4 CSV & JSON
    s_csv = data_dir / "worked_residential_takeoff_scenarios_2026.csv"
    s_json = data_dir / "worked_residential_takeoff_scenarios_2026.json"
    with s_csv.open(newline="", encoding="utf-8") as f:
        s_rows = list(csv.DictReader(f))
    s_doc = json.loads(s_json.read_text(encoding="utf-8"))
    check(len(s_rows) == 13 and len(s_doc["records"]) == 13, "Worked scenarios dataset has 13 scenarios in CSV & JSON")
    s_by_id = {r["scenario_id"]: r for r in s_rows}

    # Verify exact math on key worked scenarios
    sc1 = calculate_concrete_takeoff("slab", length_ft=20, width_ft=20, thickness_in=4, waste_pct=10)
    check(sc1["total_yd3"] == 5.43 and sc1["billed_yd3"] == 5.5 and sc1["bags_80lb"] == 245, "20x20 slab 4in math")
    check(abs(float(s_by_id["20x20_garage_workshop_slab_4in"]["primary_cost_usd"]) - sc1["readymix_delivered_usd"]) < 0.02, "20x20 slab CSV cost match")

    sc2 = calculate_concrete_takeoff("slab", length_ft=24, width_ft=24, thickness_in=6, waste_pct=8, price_per_yd3=182, rebar_factor_per_sqft=1.55)
    check(sc2["total_yd3"] == 11.52 and sc2["truck_loads"] == 2 and sc2["rebar_20ft_sticks"] == 45, "24x24 garage slab 6in math")
    check(abs(float(s_by_id["24x24_heavy_garage_slab_6in"]["primary_cost_usd"]) - sc2["readymix_delivered_usd"]) < 0.02, "24x24 garage CSV cost match")

    sc3 = calculate_concrete_takeoff("slab", length_ft=16, width_ft=12, thickness_in=4, waste_pct=10)
    check(sc3["total_yd3"] == 2.61 and sc3["bags_80lb"] == 118 and sc3["readymix_delivered_usd"] < sc3["bagged_80lb_usd"], "12x16 patio short-load breakeven")
    check(abs(float(s_by_id["12x16_backyard_patio_shortload_breakeven"]["primary_cost_usd"]) - sc3["readymix_delivered_usd"]) < 0.02, "12x16 patio CSV match")

    sc4 = calculate_concrete_takeoff("steps", width_ft=5, step_count=4, step_run_in=11, step_rise_in=7, thickness_in=4, waste_pct=10)
    check(sc4["total_yd3"] == 1.34 and sc4["bags_80lb"] == 61 and sc4["bagged_80lb_usd"] < sc4["readymix_delivered_usd"], "4-step porch stairs bagged wins")
    check(abs(float(s_by_id["4_step_concrete_porch_stairs_5ft"]["primary_cost_usd"]) - sc4["bagged_80lb_usd"]) < 0.02, "4-step stairs CSV match")

    sc5 = calculate_concrete_takeoff("column", diameter_in=12, height_ft=3.5, quantity=6, waste_pct=10)
    check(sc5["total_yd3"] == 0.67 and sc5["bags_80lb"] == 31 and sc5["bagged_80lb_usd"] < sc5["readymix_delivered_usd"], "6x 12in frost piers bagged wins")
    check(abs(float(s_by_id["deck_footing_piers_6_holes_12in_x_42in"]["primary_cost_usd"]) - sc5["bagged_80lb_usd"]) < 0.02, "6x footing piers CSV match")

    sc6 = calculate_gravel_mulch("crushed-gravel", length_ft=24, width_ft=12, depth_in=4, waste_pct=15)
    check(sc6["total_us_tons"] == 5.72 and sc6["dump_truck_loads"] == 1, "24x12 gravel driveway tonnage")
    check(abs(float(s_by_id["24x12_gravel_driveway_57_stone_4in"]["primary_cost_usd"]) - sc6["delivered_usd"]) < 0.02, "24x12 gravel CSV match")

    sc7 = calculate_gravel_mulch("crushed-gravel", length_ft=50, width_ft=12, depth_in=4, waste_pct=15, delivery_fee=135)
    check(sc7["total_us_tons"] == 11.93 and sc7["dump_truck_loads"] == 1, "50x12 gravel driveway tonnage")
    check(abs(float(s_by_id["50x12_gravel_driveway_57_stone_4in"]["primary_cost_usd"]) - sc7["delivered_usd"]) < 0.02, "50x12 gravel CSV match")

    sc8 = calculate_deck_takeoff(deck_length_ft=16, deck_width_ft=12, joist_spacing_in=12, decking_board_price_usd=44.0)
    check(sc8["joist_count"] == 17 and sc8["concrete_piers"] == 3, "12x16 composite deck 12in OC")
    check(abs(float(s_by_id["12x16_composite_deck_12in_oc"]["primary_cost_usd"]) - sc8["deck_material_usd"]) < 0.02, "12x16 composite deck CSV match")

    sc9 = calculate_deck_takeoff(deck_length_ft=20, deck_width_ft=12, joist_spacing_in=16, decking_board_price_usd=19.0)
    check(sc9["joist_count"] == 16 and sc9["decking_boards_12ft"] == 58 and sc9["deck_material_usd"] == 1980.0, "20x12 wood deck matches beam-deck-engine default")
    check(abs(float(s_by_id["20x12_treated_wood_deck_16in_oc"]["primary_cost_usd"]) - sc9["deck_material_usd"]) < 0.02, "20x12 wood deck CSV match")

    sc10 = calculate_fence_takeoff(fence_run_ft=120, fence_height_ft=6, post_spacing_ft=8, gate_count=1)
    check(sc10["fence_posts_4x4"] == 17 and sc10["fence_rails_2x4"] == 45 and sc10["fence_pickets"] == 275 and sc10["fence_material_usd"] == 1807.5, "120ft fence matches beam-deck-engine default")
    check(abs(float(s_by_id["120ft_privacy_fence_6ft_high"]["primary_cost_usd"]) - sc10["fence_material_usd"]) < 0.02, "120ft fence CSV match")

    sc11 = calculate_paint_drywall([
        {"length_ft": 18, "width_ft": 14, "height_ft": 9, "doors": 2, "windows": 3},
        {"length_ft": 14, "width_ft": 12, "height_ft": 9, "doors": 2, "windows": 2},
    ])
    check(sc11["total_paintable_sqft"] == 1305.0 and sc11["drywall_sheets"] == 45 and sc11["total_material_usd"] == 1369.5, "Drywall+paint matches paint-drywall-engine default")
    check(abs(float(s_by_id["multi_room_drywall_paint_takeoff"]["primary_cost_usd"]) - sc11["total_material_usd"]) < 0.02, "Drywall+paint CSV match")

    sc12 = calculate_roofing_takeoff(horizontal_footprint_sqft=1968.0, pitch_rise_over_12=6.0, waste_pct=10.0)
    check(sc12["roofing_squares"] == 25 and sc12["shingle_bundles"] == 75, "2200sqft gable roof squares/bundles")
    check(abs(float(s_by_id["2200sqft_gable_roof_architectural_shingles"]["primary_cost_usd"]) - sc12["roofing_material_usd"]) < 0.02, "Roofing takeoff CSV match")

    sc13_steel = calculate_simply_supported_beam(span_ft=16, uniform_load_plf=450, point_load_lbs=1200, section_id="w10x22")
    sc13_lvl2 = calculate_simply_supported_beam(span_ft=16, uniform_load_plf=450, point_load_lbs=1200, section_id="lvl-2ply-11875")
    sc13_lvl3 = calculate_simply_supported_beam(span_ft=16, uniform_load_plf=450, point_load_lbs=1200, section_id="lvl-3ply-14")
    check(sc13_steel["passes_overall"] and not sc13_lvl2["passes_overall"] and sc13_lvl3["passes_overall"], "16ft beam W10x22 PASS, 2-ply LVL FAIL, 3-ply LVL PASS")
    check(abs(float(s_by_id["16ft_w10x22_steel_beam_vs_lvl_check"]["primary_cost_usd"]) - sc13_steel["estimated_beam_usd"]) < 0.02, "Beam check CSV match")

    # Verify JSON/CSV consistency for all 13 worked scenarios
    for r, jr in zip(s_rows, s_doc["records"]):
        check(r["scenario_id"] == jr["scenario_id"], f"Scenario ID order match: {r['scenario_id']}")
        check(abs(float(r["primary_cost_usd"]) - float(jr["primary_cost_usd"])) < 0.01, f"Scenario cost match: {r['scenario_id']}")

    print(f"ALL {passed} SELF-TEST ASSERTIONS PASSED (4 CSV + 4 JSON datasets verified against deterministic formulas).")
    return passed


def main() -> None:
    parser = argparse.ArgumentParser(description="2026 U.S. Residential Construction Takeoff & Benchmark CLI")
    parser.add_argument("--self-test", action="store_true", help="Run full formula and CSV/JSON consistency test suite")
    sub = parser.add_subparsers(dest="cmd")

    p_c = sub.add_parser("concrete", help="Concrete slab/column/steps/footing takeoff")
    p_c.add_argument("--shape", choices=["slab", "footing", "column", "steps"], default="slab")
    p_c.add_argument("--length", type=float, default=20.0)
    p_c.add_argument("--width", type=float, default=16.0)
    p_c.add_argument("--thickness", type=float, default=4.0)
    p_c.add_argument("--diameter", type=float, default=12.0)
    p_c.add_argument("--height", type=float, default=4.0)
    p_c.add_argument("--quantity", type=int, default=1)
    p_c.add_argument("--step-count", type=int, default=4)
    p_c.add_argument("--waste", type=float, default=10.0)
    p_c.add_argument("--price-yd3", type=float, default=DEFAULT_READYMIX_USD_PER_YD3)

    p_g = sub.add_parser("gravel", help="Bulk aggregate, gravel, sand, topsoil or mulch tonnage")
    p_g.add_argument("--material", choices=list(BULK_MATERIALS.keys()), default="crushed-gravel")
    p_g.add_argument("--length", type=float, default=50.0)
    p_g.add_argument("--width", type=float, default=12.0)
    p_g.add_argument("--depth", type=float, default=4.0)
    p_g.add_argument("--waste", type=float, default=15.0)

    p_b = sub.add_parser("beam", help="Simply-supported steel/LVL/timber beam bending & deflection check")
    p_b.add_argument("--span", type=float, default=16.0)
    p_b.add_argument("--uniform", type=float, default=450.0)
    p_b.add_argument("--point", type=float, default=1200.0)
    p_b.add_argument("--section", choices=list(BEAM_SECTIONS.keys()), default="w10x22")
    p_b.add_argument("--defl-limit", type=int, choices=[240, 360, 480], default=360)

    p_d = sub.add_parser("deck", help="Wood or composite deck lumber & footing takeoff")
    p_d.add_argument("--length", type=float, default=20.0)
    p_d.add_argument("--width", type=float, default=12.0)
    p_d.add_argument("--joist-spacing", type=int, choices=[12, 16, 24], default=16)
    p_d.add_argument("--board-price", type=float, default=19.0)

    p_f = sub.add_parser("fence", help="Privacy fence posts, rails, pickets & post concrete")
    p_f.add_argument("--run", type=float, default=120.0)
    p_f.add_argument("--height", type=int, choices=[6, 8], default=6)
    p_f.add_argument("--post-spacing", type=int, choices=[6, 8], default=8)
    p_f.add_argument("--gates", type=int, default=1)

    p_r = sub.add_parser("roof", help="Asphalt shingle roofing squares & underlayment takeoff")
    p_r.add_argument("--footprint", type=float, default=1968.0)
    p_r.add_argument("--pitch", type=float, default=6.0)
    p_r.add_argument("--waste", type=float, default=10.0)

    args = parser.parse_args()
    if args.self_test:
        run_self_test()
        return

    if args.cmd == "concrete":
        res = calculate_concrete_takeoff(
            shape=args.shape,
            length_ft=args.length,
            width_ft=args.width,
            thickness_in=args.thickness,
            diameter_in=args.diameter,
            height_ft=args.height,
            quantity=args.quantity,
            step_count=args.step_count,
            waste_pct=args.waste,
            price_per_yd3=args.price_yd3,
        )
    elif args.cmd == "gravel":
        res = calculate_gravel_mulch(args.material, args.length, args.width, args.depth, args.waste)
    elif args.cmd == "beam":
        res = calculate_simply_supported_beam(args.span, args.uniform, args.point, args.section, args.defl_limit)
    elif args.cmd == "deck":
        res = calculate_deck_takeoff(args.length, args.width, args.joist_spacing, decking_board_price_usd=args.board_price)
    elif args.cmd == "fence":
        res = calculate_fence_takeoff(args.run, args.height, args.post_spacing, gate_count=args.gates)
    elif args.cmd == "roof":
        res = calculate_roofing_takeoff(args.footprint, args.pitch, args.waste)
    else:
        parser.print_help()
        sys.exit(0)

    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
