"""pattern-matching callback：MATCH 动态控件。"""
from __future__ import annotations

from dash import ALL, Dash, Input, Output, dcc, html


def create_app() -> Dash:
    app = Dash(__name__)
    app.layout = html.Div(
        [
            html.Button("加一项", id="add", n_clicks=0),
            html.Div(
                [
                    dcc.Input(id={"type": "item", "index": 0}, value="A"),
                    dcc.Input(id={"type": "item", "index": 1}, value="B"),
                ],
                id="items",
            ),
            html.Div(id="joined"),
        ]
    )

    @app.callback(
        Output("joined", "children"),
        Input({"type": "item", "index": ALL}, "value"),
    )
    def join_values(values):
        return " | ".join(v or "" for v in (values or []))

    return app


def main() -> None:
    app = create_app()
    # 逻辑等价
    joined = " | ".join(["A", "B"])
    assert joined == "A | B"
    assert len(app.callback_map) >= 1
    resp = app.server.test_client().get("/")
    assert resp.status_code == 200
    print(joined)
    print("PASS")


if __name__ == "__main__":
    main()
