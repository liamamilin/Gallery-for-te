"""多输出 callback：一次返回标题与正文。"""
from __future__ import annotations

from dash import Dash, Input, Output, dcc, html


def split_label(city: str) -> tuple[str, str]:
    city = city or ""
    return f"城市：{city}", f"{city} 的详情面板"


def create_app() -> Dash:
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dcc.Dropdown(id="city", options=["北京", "上海"], value="北京"),
            html.H4(id="title"),
            html.Div(id="body"),
        ]
    )

    @app.callback(
        Output("title", "children"),
        Output("body", "children"),
        Input("city", "value"),
    )
    def _cb(city):
        return split_label(city)

    return app


def main() -> None:
    app = create_app()
    t, b = split_label("上海")
    assert t == "城市：上海" and "详情" in b
    assert len(app.callback_map) >= 1
    resp = app.server.test_client().get("/")
    assert resp.status_code == 200
    print(t, b)
    print("PASS")


if __name__ == "__main__":
    main()
