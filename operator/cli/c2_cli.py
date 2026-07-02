import click, requests
from rich.console import Console
from rich.table import Table
from rich import print as rprint
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../.."))
from shared.mitre_mapper import tag_command

console = Console()
C2_URL  = "http://127.0.0.1:5000"

@click.group()
def cli():
    """RedOps C2 Operator Console"""
    pass

@cli.command()
def agents():
    """List all active agents"""
    resp = requests.get(f"{C2_URL}/agents").json()
    table = Table(title="Active Agents", style="bold red")
    for col in ["ID", "Hostname", "IP", "OS", "User", "Status", "Last Seen"]:
        table.add_column(col)
    for a in resp:
        table.add_row(
            a["id"][:8]+"…", a["hostname"], a["ip"],
            a["os"], a["user"], a["status"], a["last_seen"]
        )
    console.print(table)

@cli.command()
@click.argument("agent_id")
@click.argument("command")
def task(agent_id, command):
    """Queue a command for an agent"""
    tid, tname = tag_command(command)
    resp = requests.post(f"{C2_URL}/task", json={
        "agent_id": agent_id,
        "command": command,
        "mitre_tag": f"{tid} – {tname}"
    }).json()
    rprint(f"[green][+] Task queued: {resp['task_id']} | MITRE: {tid} ({tname})[/green]")

@cli.command()
@click.argument("agent_id")
def results(agent_id):
    """View task results for an agent"""
    tasks = requests.get(f"{C2_URL}/tasks/{agent_id}").json()
    for t in tasks:
        rprint(f"\n[bold cyan]Task {t['id']}[/bold cyan] | {t['mitre']} | {t['status']}")
        rprint(f"[yellow]CMD:[/yellow] {t['command']}")
        if t["result"]:
            rprint(f"[white]{t['result']}[/white]")

if __name__ == "__main__":
    cli()
