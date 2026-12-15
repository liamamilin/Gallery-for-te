"""typer.Exit / Exit(code=...) 控制退出码。"""
from __future__ import annotations

import typer
from typer.testing import CliRunner

app = typer.Typer(add_completion=False)


@app.command()
def check(ok: bool = typer.Option(True, "--ok/--fail")) -> None:
    if not ok:
        typer.echo("failed", err=True)
        raise typer.Exit(code=3)
    typer.echo("ok")


def main() -> None:
    runner = CliRunner()
    good = runner.invoke(app, ["--ok"])
    bad = runner.invoke(app, ["--fail"])
    assert good.exit_code == 0 and "ok" in good.output
    assert bad.exit_code == 3
    print(f"good={good.exit_code} bad={bad.exit_code}")
    print("PASS")


if __name__ == "__main__":
    main()
