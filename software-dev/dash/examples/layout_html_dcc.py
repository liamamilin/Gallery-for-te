"""Dash layout：html + dcc 组件树。"""
from __future__ import annotations

from dash import Dash, dcc, html


def create_app() -> Dash:
    app = Dash(__name__)
    app.layout = html.Div(
        [
            html.H1("仪表盘", id="title"),
            dcc.Input(id="q", type="text", value="hello"),
            dcc.Dropdown(id="city", options=["北京", "上海"], value="北京"),
            html.Div(id="out"),
        ]
    )
    return app


def main() -> None:
    app = create_app()
    assert app.layout is not None
    client = app.server.test_client()
    resp = client.get("/")
    assert resp.status_code == 200
    print("status", resp.status_code)
    print("PASS")


if __name__ == "__main__":
    main()
