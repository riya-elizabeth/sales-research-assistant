"""The three baseline prompt variants.

The axis these explore is ANTI-HALLUCINATION GUARDRAILING — because hallucination is
the baseline's entire story. Tier 1 has no retrieval and no grounding, so the only
lever it has against making things up is the prompt itself. These three variants ask:
*how far does prompt engineering alone push faithfulness before you actually need
retrieval (which is Tier 2's whole reason to exist)?*

  V1 naive   — no guardrails. Expected to confidently invent specifics.
  V2 hedged  — asks the model to stay general when unsure.
  V3 flagged — asks the model to tag each point's confidence and never invent
               names/dates/numbers, omitting rather than guessing.

The SYSTEM prompt is shared across all three (it sets the role + the task). Only the
guardrail language in the user message changes. That isolation is deliberate: the one
thing varying between runs is the guardrail, so any difference in output is attributable
to it.
"""

# The three variant names, in order. Imported by the runner so there's a single
# source of truth for "what variants exist."
VARIANTS = ["naive", "hedged", "flagged"]

# Shared across every variant. Establishes the persona and the task. Note it says
# nothing about honesty/hallucination — that's what the variants layer on, so the
# baseline (V1) is a genuine no-guardrail control.
SYSTEM_PROMPT = (
    "You are a sales research assistant helping a Sales Development Rep (SDR) at an "
    "early-stage startup prepare for cold outreach. Given a company name, you produce "
    "concise, personalized talking points the rep can use to open a conversation. "
    "You return only the structured talking points — no preamble."
)

# Guardrail language layered into the user message, keyed by variant.
_GUARDRAILS = {
    "naive": "",
    "hedged": (
        "\n\nOnly state facts you are confident are true about this company. "
        "If you are unsure about a specific detail, stay general rather than guessing. "
        "Do not invent specifics."
    ),
    "flagged": (
        "\n\nFor every talking point, set its `confidence` field to \"confident\" or "
        "\"uncertain\" based on how sure you are the underlying fact is true. "
        "Never invent specific names, dates, funding amounts, customer counts, or "
        "metrics — if you don't actually know a specific, omit it rather than guessing. "
        "It is better to give a general-but-true point than a specific-but-fabricated one."
    ),
}


def build_user_message(company_name: str, variant: str) -> str:
    """Assemble the user-turn prompt for one company under one variant.

    Input is the company NAME ONLY — no CRM notes, no web data. That's deliberate:
    withholding context is what makes this the baseline, and it lets disambiguation
    failures (wrong 'Linear', made-up details) surface as a real finding.
    """
    if variant not in _GUARDRAILS:
        raise ValueError(f"Unknown variant {variant!r}; expected one of {VARIANTS}")
    base = (
        f"Generate cold-outreach talking points for the company: {company_name}."
    )
    return base + _GUARDRAILS[variant]
