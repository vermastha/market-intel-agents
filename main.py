#!/usr/bin/env python3
"""
Market Intelligence Agent Pipeline
Usage:
    python main.py --company openai
    python main.py --company stripe --focus "competitive threats"
    python main.py --company anthropic --focus "investment opportunity" --output report.json
"""
from __future__ import annotations
import argparse
import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
import anthropic

load_dotenv()


def main():
    parser = argparse.ArgumentParser(
        description="Multi-Agent Market Intelligence Pipeline",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --company openai
  python main.py --company stripe --focus "competitive moat analysis"
  python main.py --company anthropic --focus "investment opportunity" --output report.json

Built-in demo companies: openai, anthropic, stripe
Any other company name will use AI-generated analysis with generic fallbacks.
        """,
    )
    parser.add_argument("--company", required=True, help="Company name to research")
    parser.add_argument(
        "--focus",
        default="overall business assessment",
        help="Research focus (default: 'overall business assessment')",
    )
    parser.add_argument("--output", help="Save full JSON report to this file")
    parser.add_argument("--quiet", action="store_true", help="Suppress progress logs")
    args = parser.parse_args()

    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        print("Error: ANTHROPIC_API_KEY environment variable not set.")
        print("Set it with: export ANTHROPIC_API_KEY=your-key-here")
        sys.exit(1)

    # Import here to avoid slow startup if API key check fails
    from src.agents.orchestrator import OrchestratorAgent
    from src.utils.display import console, print_header, print_report

    client = anthropic.Anthropic(api_key=api_key)

    print_header(args.company, args.focus)

    orchestrator = OrchestratorAgent(client, verbose=not args.quiet)

    try:
        report = orchestrator.run(company=args.company, focus=args.focus)
    except Exception as e:
        print(f"\n[ERROR] Pipeline failed: {e}")
        if not args.quiet:
            import traceback
            traceback.print_exc()
        sys.exit(1)

    print_report(report, orchestrator.run_stats)

    if args.output:
        output_path = Path(args.output)
        output_path.write_text(json.dumps(report.model_dump(), indent=2))
        console.print(f"[dim]Report saved to {output_path}[/dim]\n")


if __name__ == "__main__":
    main()
