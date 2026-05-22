import click, asyncio
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from .pipeline import GovernancePipeline
from .agents.proposal_collector import ProposalCollector

console = Console()

@click.group()
def cli():
    """GovernanceAI — Read every proposal. Vote like you read every proposal."""
    pass

@cli.command()
@click.argument("proposal_id")
def analyze(proposal_id: str):
    """Analyze a governance proposal."""
    console.print(Panel(f"[bold blue]GovernanceAI[/] — Analyzing {proposal_id}..."))
    pipeline = GovernancePipeline()
    result = asyncio.run(pipeline.analyze_proposal(proposal_id))
    color_map = {"for": "green", "against": "red", "abstain": "yellow"}
    console.print(f"\n[bold]Proposal:[/] {result.proposal_id} ({result.dao})")
    console.print(f"[bold]Impact:[/] {result.impact_level.upper()}")
    console.print(f"[bold]Recommendation:[/] [{color_map.get(result.recommendation, 'white')}]{result.recommendation.upper()}[/]")
    console.print(f"[bold]Reasoning:[/] {result.reasoning}")
    if result.risks:
        console.print(f"[bold]Risks:[/]")
        for r in result.risks: console.print(f"  • {r}")
    if result.benefits:
        console.print(f"[bold]Benefits:[/]")
        for b in result.benefits: console.print(f"  • {b}")

@cli.command()
def proposals():
    """List active governance proposals."""
    collector = ProposalCollector()
    table = Table(title="Active Proposals")
    table.add_column("ID"); table.add_column("DAO"); table.add_column("Title"); table.add_column("For", justify="right"); table.add_column("Against", justify="right")
    for p in collector.get_active_proposals():
        table.add_row(p.id, p.dao, p.title[:40], f"{p.votes_for:,}", f"{p.votes_against:,}")
    console.print(table)

@cli.command()
def status():
    """System status."""
    from .config import MIMO_API_KEY
    from .db import get_db
    console.print(Panel("[bold blue]GovernanceAI Status[/]"))
    console.print(f"  API Key: {'✅' if MIMO_API_KEY else '❌'}")
    conn = get_db()
    rows = conn.execute("SELECT COUNT(*) as c FROM analyses").fetchone()
    console.print(f"  Analyses: {rows['c']}")
