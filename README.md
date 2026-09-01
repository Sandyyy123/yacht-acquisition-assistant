> **⚠️ Proprietary — All Rights Reserved.** © 2026 Sandeep Grover. This repository is licensed to Sandeep Grover and may **not** be used, run, copied, modified, distributed, or used to train models without prior written permission. Public visibility does not grant a license. See [LICENSE](LICENSE).

---

# Yacht Acquisition Assistant - demo

A working slice of a private acquisition assistant for a yacht brokerage. It
ingests a marine survey, retrieves the relevant condition notes (RAG), and
produces an **auditable** valuation range + opening offer that accounts for
survey-flagged remediation. GPT/Claude sit on top to phrase the negotiation -
the numbers themselves are deterministic, so nothing is hallucinated.

## Architecture

```
 Survey PDF ─► survey_ingest.py ─► chunks ─┐
                                           ├─► retrieve()  ─► context (cited)
 Sold comps ─► valuation.py  ─► range/offer┘                         │
                                                                     ▼
                                              GPT / Claude  ─► negotiation draft
                                                                     │
                                              deal history DB ◄──────┘  (learns)
```

The full product wraps this spine in **Open WebUI** (private front end), wires
**GPT + Claude** via API, adds **Gmail/Drive** ingestion, a **deal-history
database**, and **Playwright** comp-gathering (incl. authorized BoatWizard /
SoldBoats).

## Run the demo (no API keys, no paid deps)

```bash
python main.py            # full pipeline: ingest -> retrieve -> value -> draft
python valuation.py       # valuation core on sample comps
python survey_ingest.py   # survey chunking (pass a PDF path to parse a real one)
```

## Files

| File | Role |
|------|------|
| `valuation.py` | Deterministic, auditable valuation + offer logic |
| `survey_ingest.py` | Marine survey PDF -> RAG-ready chunks (PyMuPDF + OCR hook) |
| `main.py` | End-to-end: ingest -> retrieve -> value -> draft negotiation |

Built by Dr. Sandeep Grover - PhD (Data Science). AI engineering: RAG, Open
WebUI, GPT & Claude APIs, Playwright, Gmail/Drive automation.
