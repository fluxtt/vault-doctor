import typer

app = typer.Typer(help="Check and maintain an Obsidian Zettelkasten vault.")

@app.command()
def check() -> None:
    """Check the vault and write a health report."""
    typer.echo("check: not implemented yet")
    
@app.callback()
def main() -> None:
    pass
