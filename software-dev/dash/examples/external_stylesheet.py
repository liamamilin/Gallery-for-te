"""stylesheet：外部 CSS 链接挂到 Dash。"""
from __future__ import annotations

from dash import Dash, html


CSS = "https://cdn.jsdelivr.net/npm/water.css@2/out/water.min.css"


def create_app() -> Dash:
    app = Dash(__name__, external_stylesheets=[CSS])
    app.layout = html.Div([html.H1("带样式的页面"), html.P("external_stylesheets")])
    return app


def main() -> None:
    app = create_app()
    sheets = list(app.config.external_stylesheets)
    assert CSS in sheets
    resp = app.server.test_client().get("/")
    assert resp.status_code == 200
    print(sheets)
    print("PASS")


if __name__ == "__main__":
    main()
