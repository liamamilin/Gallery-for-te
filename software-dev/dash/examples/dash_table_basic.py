"""dash_table：可排序表格展示。"""
from __future__ import annotations

from dash import Dash, dash_table, html


DATA = [
    {"城市": "北京", "销量": 120},
    {"城市": "上海", "销量": 95},
]


def create_app() -> Dash:
    app = Dash(__name__)
    app.layout = html.Div(
        [
            html.H3("销售表"),
            dash_table.DataTable(
                id="table",
                columns=[{"name": c, "id": c} for c in ["城市", "销量"]],
                data=DATA,
                sort_action="native",
            ),
        ]
    )
    return app


def main() -> None:
    app = create_app()
    assert len(DATA) == 2
    resp = app.server.test_client().get("/")
    assert resp.status_code == 200
    print(DATA)
    print("PASS")


if __name__ == "__main__":
    main()
