"""富帮助：help / epilog，invoke --help。"""
from __future__ import annotations

import typer
from typer.testing import CliRunner

app = typer.Typer(
    add_completion=False,
    help="演示 Typer 帮助文本。",
    epilog="更多见官方文档。",
)


@app.command()
def run(
    jobs: int = typer.Option(2, "--jobs", "-j", help="并行任务数"),
) -> None:
    """运行任务。"""
    typer.echo(f"jobs={jobs}")


def main() -> None:
    runner = CliRunner()
    r = runner.invoke(app, ["--help"])
    assert r.exit_code == 0, r.output
    assert "演示 Typer 帮助文本" in r.output or "jobs" in r.output.lower()
    assert "--jobs" in r.output or "-j" in r.output
    print("help_ok=True")
    print("PASS")


if __name__ == "__main__":
    main()
