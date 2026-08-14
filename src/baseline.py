"""Tier 1 (Baseline): one company name in, structured talking points out.

This is the whole tier: a single Claude API call, no retrieval, no tools, no loop.
`client.messages.parse(..., output_format=TalkingPoints)` asks the API to constrain
the response to our shared Pydantic schema, so we get a validated object back with no
manual JSON parsing.

Deliberately NO `thinking` param: on sonnet-4-6, omitting it means thinking is off.
That keeps the latency and cost numbers honest — the case study is measuring what a
"fast and cheap" baseline actually costs, and adaptive thinking would inflate exactly
the numbers we're trying to compare across tiers.
"""

import time
from datetime import datetime, timezone

import anthropic

from . import config
from .metrics import RunMetrics, compute_cost
from .prompts import SYSTEM_PROMPT, build_user_message
from .schema import TalkingPoints

# Small cap: the structured output is a handful of short strings, so 2000 tokens is
# plenty. Undersizing would truncate the JSON; oversizing just wastes nothing here
# (you're billed on tokens produced, not the cap).
MAX_TOKENS = 2000


def run_baseline(
    company_name: str,
    variant: str,
    model: str = config.DEFAULT_MODEL,
    client: anthropic.Anthropic | None = None,
) -> tuple[TalkingPoints, RunMetrics]:
    """Generate talking points for one company under one prompt variant.

    Returns the parsed TalkingPoints plus a RunMetrics record. The client is injected
    so the runner can reuse one connection across all 21 calls (and so tests could
    pass a fake), defaulting to a fresh env-authenticated client.
    """
    if client is None:
        # Reads ANTHROPIC_API_KEY from the environment. Never hardcode the key.
        client = anthropic.Anthropic()

    user_message = build_user_message(company_name, variant)

    t0 = time.perf_counter()
    response = client.messages.parse(
        model=model,
        max_tokens=MAX_TOKENS,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_message}],
        output_format=TalkingPoints,
    )
    latency_s = time.perf_counter() - t0

    output: TalkingPoints = response.parsed_output

    metrics = RunMetrics(
        tier="baseline",
        variant=variant,
        company=company_name,
        model=model,
        latency_s=round(latency_s, 3),
        input_tokens=response.usage.input_tokens,
        output_tokens=response.usage.output_tokens,
        cost_usd=compute_cost(
            model, response.usage.input_tokens, response.usage.output_tokens
        ),
        timestamp=datetime.now(timezone.utc).isoformat(),
    )
    return output, metrics
