"""Argument 与 Option：必选路径 + 可选 flag。"""
from __future__ import annotations

from pathlib import Path
from typing import Optional

import typer
from typer.testing import CliRunner

app = typer.Typer(add_completion=False)


@app.command()
def convert(
    src: Path = typer.Argument(..., help="输入文件"),
    dest: Optional[Path] = typer.Option(None, "--dest", "-d", help="输出路径"),
    force: bool = typer.Option(False, "--force", help="覆盖"),
) -> None:
    out = dest or src.with_suffix(".out")
    typer.echo(f"src={src.name} dest={out.name} force={force}")


def main() -> None:
    runner = CliRunner()
    r = runner.invoke(app, ["in.txt", "-d", "out.bin", "--force"])
    assert r.exit_code == 0, r.output
    assert "src=in.txt" in r.output and "dest=out.bin" in r.output and "force=True" in r.output
    print(r.output.strip())
    print("PASS")


if __name__ == "__main__":
    main()
