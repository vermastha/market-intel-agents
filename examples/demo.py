#!/usr/bin/env python3
"""
Demo script showcasing the multi-agent pipeline on three built-in companies.
Run: python examples/demo.py
"""
from __future__ import annotations
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dotenv import load_dotenv
import anthropic
from rich.console import Console

load_dotenv()

console = Console()

DEMOS = [
    ("openai",    "competitive positioning and market threats"),
    ("anthropic", "investment opportunity assessment"),
    ("stripe",    "financial health and growth trajectory"),
]


def run_demo():
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        console.print("[red]ANTHROPIC_API_KEY not set. Copy .env.example → .env and add your key.[/red]")
        sys.exit(1)

    from src.agents.orchestrator import OrchestratorAgent
    from src.utils.display import print_header, print_report

    client = anthropic.Anthropic(api_key=api_key)

    console.print("\n[bold cyan]Multi-Agent Market Intelligence Pipeline — Demo[/bold cyan]")
    console.print("[dim]Running analysis on 3 companies...[/dim]\n")

    for company, focus in DEMOS:
        print_header(company, focus)
        orchestrator = OrchestratorAgent(client, verbose=True)
        report = orchestrator.run(company=company, focus=focus)
        print_report(report, orchestrator.run_stats)
        console.print("\n" + "=" * 80 + "\n")


if __name__ == "__main__":
    run_demo()
