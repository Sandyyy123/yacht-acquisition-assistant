"""End-to-end demo: ingest a survey, retrieve context, value the vessel.

This is the deterministic spine the Open WebUI assistant calls into. The LLM
(GPT or Claude) is used to *phrase* the negotiation and explain the result; the
numbers themselves come from valuation.py so they are always auditable.

Run:  python main.py
"""
from __future__ import annotations

from valuation import Comp, Vessel, valuation_range
from survey_ingest import ingest


def retrieve(chunks, query: str, k: int = 3):
    """Tiny keyword retriever standing in for the vector store in the demo."""
    terms = [t.lower() for t in query.split()]
    scored = []
    for c in chunks:
        score = sum(c.text.lower().count(t) for t in terms)
        if score:
            scored.append((score, c))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [c for _, c in scored[:k]]


def draft_negotiation(result: dict, context) -> str:
    """Where GPT/Claude would generate prose. Deterministic stub for the demo."""
    flags = "; ".join(result["survey_flags"]) or "no major survey flags"
    return (
        f"Opening offer for the {result['vessel']}: "
        f"${result['suggested_offer']:,.0f}. "
        f"Comps ({result['comps_used']}) sold ${result['valuation_low']:,.0f}"
        f"-${result['valuation_high']:,.0f} (median ${result['valuation_median']:,.0f}, "
        f"{result['median_days_on_market']} days on market). "
        f"Offer reflects {flags} and ${result['remediation_cost']:,.0f} remediation. "
        f"Grounded in: {', '.join(sorted({c.source for c in context}))}."
    )


def run():
    chunks = ingest()
    context = retrieve(chunks, "rigging hull blister condition")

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

    result = valuation_range(comps, vessel)

    print("=== Retrieved survey context (RAG) ===")
    for c in context:
        print(f"  [{c.source} p{c.page}] {c.text}")
    print("\n=== Valuation ===")
    for k, v in result.items():
        print(f"  {k}: {v}")
    print("\n=== Draft negotiation ===")
    print(" ", draft_negotiation(result, context))


if __name__ == "__main__":
    run()
