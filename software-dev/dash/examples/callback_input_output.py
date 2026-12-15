"""callback：Input → Output 文本同步。"""
from __future__ import annotations

from dash import Dash, Input, Output, dcc, html


def sync_text(value: str) -> str:
    return f"同步：{value or ''}"


def create_app() -> Dash:
    app = Dash(__name__)
    app.layout = html.Div(
        [dcc.Input(id="src", value="hi"), html.Div(id="dst")]
    )

    @app.callback(Output("dst", "children"), Input("src", "value"))
    def _cb(value: str):
        return sync_text(value)

    return app


def main() -> None:
    app = create_app()
    assert sync_text("世界") == "同步：世界"
    assert len(app.callback_map) >= 1
    resp = app.server.test_client().get("/")
    assert resp.status_code == 200
    print(sync_text("世界"))
    print("status", resp.status_code)
    print("PASS")


if __name__ == "__main__":
    main()
