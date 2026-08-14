"""Per-run performance record — the second shared contract.

Every tier records the same three things the case study compares on: latency, token
usage, and dollar cost. Keeping this a plain dataclass (not tier-specific) means the
eventual comparison table just reads a pile of these, whatever tier produced them.
"""

from dataclasses import asdict, dataclass
from typing import Optional

from . import config


@dataclass
class RunMetrics:
    """Everything we measure about one (company x variant) generation."""

    tier: str
    variant: str
    company: str
    model: str
    latency_s: float
    input_tokens: int
    output_tokens: int
    cost_usd: Optional[float]  # None if the model isn't in the pricing table
    timestamp: str  # ISO 8601

    def to_dict(self) -> dict:
        return asdict(self)


def compute_cost(model: str, input_tokens: int, output_tokens: int) -> Optional[float]:
    """Dollar cost for one call. Returns None (not a guess) for unpriced models."""
    price = config.PRICING.get(model)
    if price is None:
        return None
    return (input_tokens / 1_000_000) * price["input"] + (
        output_tokens / 1_000_000
    ) * price["output"]
