"""@app.callback 与 Context 传递配置。"""
from __future__ import annotations

import typer
from typer.testing import CliRunner

app = typer.Typer(add_completion=False)


@app.callback()
def main_callback(
    ctx: typer.Context,
    verbose: bool = typer.Option(False, "--verbose", "-v"),
) -> None:
    ctx.obj = {"verbose": verbose}


@app.command()
def status(ctx: typer.Context) -> None:
    verbose = ctx.obj["verbose"]
    typer.echo(f"verbose={verbose}")


def main() -> None:
    runner = CliRunner()
    r = runner.invoke(app, ["-v", "status"])
    assert r.exit_code == 0, r.output
    assert "verbose=True" in r.output
    print(r.output.strip())
    print("PASS")


if __name__ == "__main__":
    main()
