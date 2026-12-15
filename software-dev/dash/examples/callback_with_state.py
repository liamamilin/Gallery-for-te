"""State：点击按钮时读取 State，不随输入即时触发。"""
from __future__ import annotations

from dash import Dash, Input, Output, State, dcc, html


def combine(n_clicks: int, text: str) -> str:
    return f"clicks={n_clicks or 0}; text={text or ''}"


def create_app() -> Dash:
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dcc.Input(id="text", value="草稿"),
            html.Button("提交", id="btn", n_clicks=0),
            html.Div(id="out"),
        ]
    )

    @app.callback(
        Output("out", "children"),
        Input("btn", "n_clicks"),
        State("text", "value"),
        prevent_initial_call=True,
    )
    def _cb(n_clicks, text):
        return combine(n_clicks, text)

    return app


def main() -> None:
    app = create_app()
    assert combine(2, "ok") == "clicks=2; text=ok"
    assert len(app.callback_map) >= 1
    resp = app.server.test_client().get("/")
    assert resp.status_code == 200
    print(combine(2, "ok"))
    print("PASS")


if __name__ == "__main__":
    main()
