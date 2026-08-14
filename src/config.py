"""Shared configuration: model default, pricing, and filesystem paths.

Kept deliberately tiny. The pricing table is the one thing that will silently rot,
so it carries a dated comment — cost math is only as trustworthy as these numbers.
"""

from pathlib import Path

# --- Model -----------------------------------------------------------------

# Held constant across all three tiers so that ARCHITECTURE is the only variable
# in the comparison. Overridable per run via `--model`. The user chose sonnet-4-6
# as the default: a reasonable "production" middle ground on speed/cost/quality.
DEFAULT_MODEL = "claude-sonnet-4-6"

# Price per 1,000,000 tokens (USD), as of 2026-08.
# VERIFY before trusting cost numbers: https://platform.claude.com/docs/en/about-claude/pricing
# If a model is missing here, cost is reported as None rather than guessed.
PRICING = {
    "claude-sonnet-4-6": {"input": 3.00, "output": 15.00},
    "claude-haiku-4-5": {"input": 1.00, "output": 5.00},
    "claude-opus-4-8": {"input": 5.00, "output": 25.00},
}

# --- Paths -----------------------------------------------------------------

# Project root = parent of this src/ directory.
ROOT = Path(__file__).resolve().parent.parent
EVAL_COMPANIES_PATH = ROOT / "data" / "eval_companies.json"
RESULTS_DIR = ROOT / "results" / "tier1_baseline"
