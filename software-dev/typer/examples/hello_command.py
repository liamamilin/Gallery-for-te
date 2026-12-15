"""Typer 最小命令：hello NAME。"""
from __future__ import annotations

import typer
from typer.testing import CliRunner

app = typer.Typer(add_completion=False)


@app.command()
def hello(name: str = typer.Argument("World", help="称呼")) -> None:
    """打招呼。"""
    typer.echo(f"Hello {name}")


def main() -> None:
    runner = CliRunner()
    r = runner.invoke(app, ["Ada"])
    assert r.exit_code == 0, r.output
    assert "Hello Ada" in r.output
    print(r.output.strip())
    print("PASS")


if __name__ == "__main__":
    main()
