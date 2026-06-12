from __future__ import annotations
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.rule import Rule
from rich import box
from src.models.schemas import IntelligenceReport

console = Console()


def print_header(company: str, focus: str) -> None:
    console.print()
    console.print(Panel(
        f"[bold cyan]Market Intelligence Pipeline[/bold cyan]\n"
        f"[white]Company:[/white] [yellow]{company}[/yellow]   "
        f"[white]Focus:[/white] [yellow]{focus}[/yellow]",
        border_style="cyan",
        padding=(1, 4),
    ))
    console.print()


def print_phase(phase: str, icon: str = "") -> None:
    console.print(f"\n[bold blue]{icon} {phase}[/bold blue]")
    console.print(Rule(style="blue"))


def print_agent_start(agent_name: str) -> None:
    console.print(f"  [dim]→ Running [cyan]{agent_name}[/cyan]...[/dim]")


def print_report(report: IntelligenceReport, stats: dict) -> None:
    console.print()
    console.print(Panel(
        f"[bold green]INTELLIGENCE REPORT: {report.company.upper()}[/bold green]",
        border_style="green",
        padding=(0, 2),
    ))

    # Executive Summary
    console.print(Panel(
        f"[italic]{report.executive_summary}[/italic]",
        title="[bold]Executive Summary[/bold]",
        border_style="white",
        padding=(1, 2),
    ))

    # Company Profile
    profile = report.company_profile
    console.print(f"\n[bold cyan]COMPANY PROFILE[/bold cyan]")
    info_table = Table(box=box.SIMPLE, show_header=False, padding=(0, 1))
    info_table.add_column(style="bold white", width=20)
    info_table.add_column(style="white")
    info_table.add_row("Industry", profile.industry)
    info_table.add_row("Founded", profile.founded or "Unknown")
    info_table.add_row("HQ", profile.headquarters or "Unknown")
    info_table.add_row("Business Model", profile.business_model)
    console.print(info_table)

    if profile.key_products:
        console.print(f"  [bold]Products:[/bold] {', '.join(profile.key_products[:5])}")

    if profile.recent_news:
        console.print(f"\n  [bold]Recent News:[/bold]")
        for news in profile.recent_news[:4]:
            console.print(f"    [dim]•[/dim] {news}")

    # Competitive Landscape
    comp = report.competitive_landscape
    console.print(f"\n[bold cyan]COMPETITIVE LANDSCAPE[/bold cyan]")
    console.print(f"  [bold]Market Position:[/bold] {comp.market_position}")

    if comp.direct_competitors:
        comp_table = Table(title="Direct Competitors", box=box.ROUNDED, border_style="dim")
        comp_table.add_column("Competitor", style="bold")
        comp_table.add_column("Positioning")
        comp_table.add_column("Market Share", justify="center")
        comp_table.add_column("Threat", justify="center")
        for c in comp.direct_competitors[:5]:
            threat_color = {"high": "red", "medium": "yellow", "low": "green"}.get(c.threat_level, "white")
            comp_table.add_row(
                c.name,
                c.positioning[:60] + "..." if len(c.positioning) > 60 else c.positioning,
                c.estimated_market_share or "—",
                f"[{threat_color}]{c.threat_level.upper()}[/{threat_color}]",
            )
        console.print(comp_table)

    # Financial Signals
    fin = report.financial_signals
    console.print(f"\n[bold cyan]FINANCIAL SIGNALS[/bold cyan]")
    fin_table = Table(box=box.SIMPLE, show_header=False, padding=(0, 1))
    fin_table.add_column(style="bold white", width=20)
    fin_table.add_column(style="white")
    fin_table.add_row("Funding Stage", fin.funding_stage or "Unknown")
    fin_table.add_row("Key Investors", ", ".join(fin.known_investors[:4]) if fin.known_investors else "Unknown")
    fin_table.add_row("Revenue Signals", fin.revenue_signals[:100] if fin.revenue_signals else "Unknown")
    fin_table.add_row("Valuation", fin.valuation_estimates or "Undisclosed")
    console.print(fin_table)
    if fin.financial_health_summary:
        console.print(f"  [italic dim]{fin.financial_health_summary}[/italic dim]")

    # Opportunities, Risks, Recommendations
    _print_list_section(report.key_opportunities, "KEY OPPORTUNITIES", "green")
    _print_list_section(report.key_risks, "KEY RISKS", "red")
    _print_list_section(report.strategic_recommendations, "STRATEGIC RECOMMENDATIONS", "yellow")

    # Footer stats
    confidence_color = "green" if report.confidence_score >= 0.75 else "yellow" if report.confidence_score >= 0.5 else "red"
    console.print()
    console.print(Panel(
        f"[{confidence_color}]Confidence Score: {report.confidence_score:.0%}[/{confidence_color}]   "
        f"[dim]Tokens used: {stats.get('total_tokens', 0):,}   "
        f"Review score: {stats.get('review_score', 0)}/10   "
        f"Tasks executed: {stats.get('tasks_executed', 0)}[/dim]",
        border_style="dim",
        padding=(0, 2),
    ))
    if report.data_gaps:
        console.print(f"[dim]  Data gaps: {', '.join(report.data_gaps[:3])}[/dim]")
    console.print()


def _print_list_section(items: list[str], title: str, color: str) -> None:
    if not items:
        return
    console.print(f"\n[bold {color}]{title}[/bold {color}]")
    for item in items[:5]:
        console.print(f"  [dim]•[/dim] {item}")
