# AI Sales/CRM Research Assistant — an engineering case study in right-sizing AI

Three architectures for one problem — a single-shot LLM call, a grounded RAG pipeline,
and a multi-agent orchestration — compared head-to-head on the same eval set, to answer:
**how much architectural sophistication does an SDR's talking-point research actually
need before the extra machinery stops paying for itself?**

Full framing: [`docs/business-case.md`](docs/business-case.md).

---

## Tier 1 — Baseline (this is what's built so far)

A single Claude API call: **company name in → structured JSON talking points out.**
No retrieval, no grounding, no citations. Its purpose in the study is to show how far
raw parametric knowledge gets you — and where it starts hallucinating — so the later
tiers have a floor to beat.

### The prompt-variant experiment

Tier 1's only lever against hallucination is the prompt itself, so it ships three
variants along an **anti-hallucination guardrailing** axis:

| Variant   | Guardrail                                                        |
|-----------|-----------------------------------------------------------------|
| `naive`   | none — asks for talking points, nothing more                    |
| `hedged`  | "only state what you're confident about; stay general if unsure"|
| `flagged` | tag each point confident/uncertain; never invent specifics      |

The question it probes: *how far does prompt engineering alone push faithfulness before
you actually need retrieval (Tier 2)?*

### Design notes

- **Shared contracts.** The output schema (`src/schema.py`), the metrics record
  (`src/metrics.py`), and the results layout are designed once here and reused by every
  tier — otherwise the tiers' outputs wouldn't be comparable.
- **Model held constant** across tiers (`src/config.py`, default `claude-sonnet-4-6`)
  so *architecture* is the only variable in the final comparison. Override with `--model`.
- **Structured outputs** via `client.messages.parse()` guarantee valid JSON. We give up
  "malformed JSON" as an observable failure, but the interesting baseline failure is
  *hallucinated facts*, which schema enforcement doesn't touch.
- **Name-only input.** CRM notes and web data are Tier 2's differentiator and are
  deliberately withheld, so disambiguation failures show up as a genuine finding.

---

## Setup

```bash
python3 -m venv .venv && source .venv/bin/activate   # create a venv first
pip install -U -r requirements.txt                    # upgrades anthropic to a version with messages.parse
cp .env.example .env                                  # then put your key in .env
# or: export ANTHROPIC_API_KEY=sk-ant-...
```

## Run

```bash
python -m src.run_tier1                              # all 7 companies x 3 variants (21 runs)
python -m src.run_tier1 --company Notion --variant naive   # single run, for fast iteration
python -m src.run_tier1 --model claude-haiku-4-5     # re-run the sweep on a cheaper model
```

Each run writes `results/tier1_baseline/{company}__{variant}.json` (the talking points
plus latency/token/cost metrics) and prints a summary table.

## Layout

```
src/schema.py     # SHARED output contract (TalkingPoints)
src/metrics.py    # SHARED per-run metrics + cost calc
src/config.py     # SHARED model default, dated pricing table, paths
src/prompts.py    # the 3 baseline prompt variants
src/baseline.py   # the single-shot API call
src/run_tier1.py  # CLI sweep runner
data/             # eval_companies.json (7 companies) + mock_crm_notes/ (Tier 2)
```

## Status

- [x] **Tier 1 — Baseline** (single-shot, 3 prompt variants)
- [ ] Tier 2 — Grounded RAG (mock CRM + web, citations)
- [ ] Tier 3 — Multi-agent orchestration
- [ ] Comparison table + writeup (`results.md`)
