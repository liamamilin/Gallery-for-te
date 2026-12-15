"""Option 多值：List[str] 收集重复选项。"""
from __future__ import annotations

from typing import List, Optional

import typer
from typer.testing import CliRunner

app = typer.Typer(add_completion=False)


@app.command()
def tag(
    names: Optional[List[str]] = typer.Option(None, "--name", "-n", help="可重复"),
) -> None:
    typer.echo(",".join(names or []))


def main() -> None:
    runner = CliRunner()
    r = runner.invoke(app, ["-n", "a", "-n", "b", "-n", "c"])
    assert r.exit_code == 0, r.output
    assert r.output.strip() == "a,b,c"
    print(r.output.strip())
    print("PASS")


if __name__ == "__main__":
    main()
