"""The output contract for talking points.

This is a SHARED contract, not a Tier-1 detail. All three tiers of the case study
must emit the *same* JSON shape, or their outputs can't be compared apples-to-apples
in the final table. So this schema is designed once, here, and imported by every tier.

Why Pydantic + structured outputs (client.messages.parse)?
- The Anthropic API can *constrain* the model to this exact JSON schema, so we never
  have to parse loose text or handle "the model wrapped its JSON in prose."
- We trade away one failure mode (malformed JSON) — but that was never the interesting
  one. The interesting baseline failure is *hallucinated facts*, which schema
  enforcement does nothing to prevent. So we lose nothing that matters to the study.
"""

from typing import Literal, Optional

from pydantic import BaseModel, Field


class TalkingPoint(BaseModel):
    """A single outreach talking point an SDR could use on a call or in an email."""

    point: str = Field(description="The talking point itself — one specific thing to say.")
    why_it_matters: str = Field(
        description="One sentence on why this lands with the prospect — the rationale "
        "an SDR needs to actually use it."
    )
    # Only the V3 ('flagged') prompt asks the model to fill this in. V1/V2 leave it
    # null. Making it Optional (nullable, not required) is the key trick: the schema
    # stays byte-identical across all three prompt variants AND across tiers, while
    # still letting V3 genuinely differ in behavior. If we made it required, the
    # "naive" variant wouldn't be naive anymore — the schema would force it to
    # self-rate confidence on every point.
    confidence: Optional[Literal["confident", "uncertain"]] = Field(
        default=None,
        description="How confident the model is that this point is factually true. "
        "Left null unless the prompt explicitly asks for it.",
    )


class TalkingPoints(BaseModel):
    """The full structured output for one company."""

    company_name: str = Field(description="The company these talking points are for.")
    talking_points: list[TalkingPoint] = Field(
        min_length=3,
        max_length=5,
        description="3-5 talking points, most compelling first.",
    )
    suggested_opener: str = Field(
        description="A single first-line opener the SDR could lead with."
    )
