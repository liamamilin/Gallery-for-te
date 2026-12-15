"""Option(prompt=True) 在测试中用 input 注入。"""
from __future__ import annotations

import typer
from typer.testing import CliRunner

app = typer.Typer(add_completion=False)


@app.command()
def greet(name: str = typer.Option(..., prompt="Your name")) -> None:
    typer.echo(f"hi {name}")


def main() -> None:
    runner = CliRunner()
    r = runner.invoke(app, [], input="Neo\n")
    assert r.exit_code == 0, r.output
    assert "hi Neo" in r.output
    print(r.output.strip().splitlines()[-1])
    print("PASS")


if __name__ == "__main__":
    main()
