"""dcc.Graph：Plotly figure 折线图。"""
from __future__ import annotations

from dash import Dash, dcc, html
import plotly.graph_objects as go


def make_figure() -> go.Figure:
    fig = go.Figure(data=[go.Scatter(x=[1, 2, 3], y=[3, 5, 4], mode="lines+markers")])
    fig.update_layout(title="示例曲线", margin=dict(l=40, r=20, t=40, b=40))
    return fig


def create_app() -> Dash:
    app = Dash(__name__)
    app.layout = html.Div([html.H3("图表示例"), dcc.Graph(id="g", figure=make_figure())])
    return app


def main() -> None:
    fig = make_figure()
    assert len(fig.data) == 1
    app = create_app()
    resp = app.server.test_client().get("/")
    assert resp.status_code == 200
    print("traces", len(fig.data), "points", list(fig.data[0].y))
    print("PASS")


if __name__ == "__main__":
    main()
