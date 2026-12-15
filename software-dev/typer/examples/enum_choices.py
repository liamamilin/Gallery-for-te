"""Enum 作为选项取值空间。"""
from __future__ import annotations

from enum import Enum

import typer
from typer.testing import CliRunner

app = typer.Typer(add_completion=False)


class Color(str, Enum):
    red = "red"
    green = "green"
    blue = "blue"


@app.command()
def paint(color: Color = Color.green) -> None:
    typer.echo(f"color={color.value}")


def main() -> None:
    runner = CliRunner()
    r = runner.invoke(app, ["--color", "blue"])
    assert r.exit_code == 0, r.output
    assert "color=blue" in r.output
    bad = runner.invoke(app, ["--color", "yellow"])
    assert bad.exit_code != 0
    print(r.output.strip())
    print("PASS")


if __name__ == "__main__":
    main()
