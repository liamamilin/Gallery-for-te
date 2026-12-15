"""CliRunner：单元测试式调用并检查输出。"""
from __future__ import annotations

import typer
from typer.testing import CliRunner

app = typer.Typer(add_completion=False)


@app.command()
def sum_cmd(a: int, b: int) -> None:
    typer.echo(str(a + b))


def main() -> None:
    runner = CliRunner()
    r = runner.invoke(app, ["3", "5"])
    assert r.exit_code == 0
    assert r.output.strip() == "8"
    print(f"sum={r.output.strip()}")
    print("PASS")


if __name__ == "__main__":
    main()
