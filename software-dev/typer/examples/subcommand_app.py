"""嵌套 Typer 子应用：db init / db migrate。"""
from __future__ import annotations

import typer
from typer.testing import CliRunner

app = typer.Typer(add_completion=False)
db_app = typer.Typer(help="数据库命令")
app.add_typer(db_app, name="db")


@db_app.command("init")
def db_init() -> None:
    typer.echo("db-init")


@db_app.command("migrate")
def db_migrate(revision: str = "head") -> None:
    typer.echo(f"migrate={revision}")


def main() -> None:
    runner = CliRunner()
    a = runner.invoke(app, ["db", "init"])
    b = runner.invoke(app, ["db", "migrate", "--revision", "002"])
    assert a.exit_code == 0 and "db-init" in a.output
    assert b.exit_code == 0 and "migrate=002" in b.output
    print(f"{a.output.strip()} | {b.output.strip()}")
    print("PASS")


if __name__ == "__main__":
    main()
