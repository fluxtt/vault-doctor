from pathlib import Path
from typing import Annotated

import typer

from vault_doctor.config import ConfigError, load_config
from vault_doctor.vault import Vault

app = typer.Typer(help="Check and maintain an Obsidian Zettelkasten vault.")

ConfigOption = Annotated[
    Path | None,
    typer.Option("--config", "-c", help="Path to vault-doctor.toml."),
]


@app.callback()
def main() -> None:
    pass


@app.command()
def check(config: ConfigOption = None) -> None:
    """Check the vault and write a health report."""
    try:
        cfg = load_config(config)
        vault = Vault.load(cfg.notes_path)
    except (ConfigError, FileNotFoundError) as e:
        typer.secho(str(e), fg=typer.colors.RED, err=True)
        raise typer.Exit(1) from e

    typer.echo(f"Notes loaded:      {len(vault.notes)}")
    typer.echo(f"Load errors:       {len(vault.errors)}")
    typer.echo(f"No inbound links:  {len(vault.without_inbound())}")
    typer.echo(f"Unresolved links:  {sum(len(v) for v in vault.unresolved_links().values())}")
    for err in vault.errors:
        typer.secho(f"  ! {err}", fg=typer.colors.YELLOW)
