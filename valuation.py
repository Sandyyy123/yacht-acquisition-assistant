"""Yacht acquisition assistant - valuation core.

Given a set of sold comparables and a vessel under consideration, compute a
defensible valuation range and a suggested opening offer that accounts for
survey-flagged remediation costs.

Pure-Python, no paid APIs required to run the demo. The LLM layer (GPT/Claude)
and the RAG retrieval layer plug in on top of these deterministic primitives so
the *numbers* are auditable and never hallucinated.
"""
from __future__ import annotations

import statistics
from dataclasses import dataclass, field
from typing import List


@dataclass
class Comp:
    """A sold comparable vessel."""
    make_model: str
    year: int
    length_ft: float
    sold_price: float
    days_on_market: int


@dataclass
class Vessel:
    """The vessel being valued."""
    make_model: str
    year: int
    length_ft: float
    survey_flags: List[str] = field(default_factory=list)
    remediation_cost: float = 0.0


def adjust_comp(comp: Comp, vessel: Vessel, depreciation_per_year: float = 0.04) -> float:
    """Adjust a comp's sold price toward the target vessel.

    Older boats are cheaper; we normalise each comp to the vessel's model year
    using a simple linear depreciation factor on the year gap.
    """
    year_gap = vessel.year - comp.year
    factor = 1.0 + (depreciation_per_year * year_gap)
    return round(comp.sold_price * factor, 2)


def valuation_range(comps: List[Comp], vessel: Vessel) -> dict:
    """Return a valuation range + suggested offer for the vessel."""
    if not comps:
        raise ValueError("at least one comparable is required")

    adjusted = [adjust_comp(c, vessel) for c in comps]
    low, high = min(adjusted), max(adjusted)
    median = statistics.median(adjusted)
    median_dom = statistics.median([c.days_on_market for c in comps])

    # Open below median to absorb remediation, scaled by how fresh the listing
    # is on market (fresher -> more room to negotiate down).
    freshness_discount = 0.05 if median_dom > 60 else 0.02
    suggested = median * (1 - freshness_discount) - vessel.remediation_cost

    return {
        "vessel": vessel.make_model,
        "comps_used": len(comps),
        "valuation_low": round(low, 2),
        "valuation_median": round(median, 2),
        "valuation_high": round(high, 2),
        "median_days_on_market": median_dom,
        "remediation_cost": vessel.remediation_cost,
        "suggested_offer": round(max(suggested, low * 0.9), 2),
        "survey_flags": vessel.survey_flags,
    }


if __name__ == "__main__":
    comps = [
        Comp("Beneteau Oceanis 45", 2015, 45, 189_000, 110),
        Comp("Beneteau Oceanis 45", 2016, 45, 205_000, 88),
        Comp("Beneteau Oceanis 45", 2017, 45, 232_000, 71),
        Comp("Beneteau Oceanis 45", 2014, 45, 178_000, 140),
    ]
    vessel = Vessel(
        make_model="Beneteau Oceanis 45",
        year=2016,
        length_ft=45,
        survey_flags=[
            "osmosis blisters (port hull, minor)",
            "standing rigging age 9 yrs - budget replacement",
        ],
        remediation_cost=14_000,
    )
    from pprint import pprint
    pprint(valuation_range(comps, vessel))
