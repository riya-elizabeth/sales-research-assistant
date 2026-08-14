"""CLI runner for Tier 1.

Sweeps the eval companies x prompt variants, calls the baseline once each, writes one
JSON result per run, and prints a compact summary table.

Usage:
    python -m src.run_tier1                          # all 7 companies x 3 variants
    python -m src.run_tier1 --company Notion         # one company, all variants
    python -m src.run_tier1 --company Notion --variant naive   # single run (fast iterate)
    python -m src.run_tier1 --model claude-haiku-4-5 # override the held-constant model
"""

import argparse
import json
import sys

import anthropic
from dotenv import load_dotenv

from . import config
from .baseline import run_baseline
from .prompts import VARIANTS


def load_companies() -> list[str]:
    """Return the eval company names. Tier 1 uses the NAME only — the CRM fields in
    eval_companies.json are Tier 2's job, not ours."""
    with open(config.EVAL_COMPANIES_PATH) as f:
        data = json.load(f)
    return [c["company_name"] for c in data["eval_companies"]]


def write_result(company: str, variant: str, output, metrics) -> None:
    """Persist one run as results/tier1_baseline/{company}__{variant}.json."""
    config.RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    # Slugify the company for a safe filename (e.g. spaces -> underscores).
    slug = company.replace(" ", "_").replace("/", "-")
    path = config.RESULTS_DIR / f"{slug}__{variant}.json"
    payload = {"output": output.model_dump(), "metrics": metrics.to_dict()}
    with open(path, "w") as f:
        json.dump(payload, f, indent=2)


def parse_args(argv=None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Run the Tier 1 baseline talking-point generator.")
    p.add_argument(
        "--company",
        help="Run only this company (exact name). Default: all eval companies.",
    )
    p.add_argument(
        "--variant",
        choices=VARIANTS,
        help="Run only this prompt variant. Default: all variants.",
    )
    p.add_argument(
        "--model",
        default=config.DEFAULT_MODEL,
        help=f"Model to use (held constant across tiers). Default: {config.DEFAULT_MODEL}.",
    )
    return p.parse_args(argv)


def main(argv=None) -> int:
    load_dotenv()  # pick up ANTHROPIC_API_KEY from a .env file if present
    args = parse_args(argv)

    companies = [args.company] if args.company else load_companies()
    variants = [args.variant] if args.variant else VARIANTS

    # One client reused across every call.
    try:
        client = anthropic.Anthropic()
    except Exception as e:  # missing key surfaces here as a clear message
        print(f"Could not initialize Anthropic client: {e}", file=sys.stderr)
        print("Set ANTHROPIC_API_KEY (export it, or put it in a .env file).", file=sys.stderr)
        return 1

    rows = []
    for company in companies:
        for variant in variants:
            try:
                output, metrics = run_baseline(company, variant, args.model, client=client)
            except anthropic.AuthenticationError:
                print("Authentication failed — check ANTHROPIC_API_KEY.", file=sys.stderr)
                return 1
            except anthropic.APIError as e:
                # Log and keep going so one bad call doesn't sink the whole sweep.
                print(f"[skip] {company} / {variant}: API error: {e}", file=sys.stderr)
                continue

            write_result(company, variant, output, metrics)
            rows.append(metrics)
            cost = "n/a" if metrics.cost_usd is None else f"${metrics.cost_usd:.5f}"
            print(
                f"[ok] {company:<10} {variant:<8} "
                f"{metrics.latency_s:>6.2f}s  "
                f"in={metrics.input_tokens:<5} out={metrics.output_tokens:<5} {cost}"
            )

    _print_summary(rows, args.model)
    return 0


def _print_summary(rows, model: str) -> None:
    if not rows:
        print("\nNo successful runs.")
        return
    total_cost = sum(r.cost_usd for r in rows if r.cost_usd is not None)
    avg_latency = sum(r.latency_s for r in rows) / len(rows)
    print(
        f"\n{len(rows)} runs on {model} | "
        f"avg latency {avg_latency:.2f}s | "
        f"total cost ${total_cost:.4f}"
    )
    print(f"Results written to {config.RESULTS_DIR}")


if __name__ == "__main__":
    raise SystemExit(main())
