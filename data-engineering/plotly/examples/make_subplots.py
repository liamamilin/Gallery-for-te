from plotly.subplots import make_subplots
import plotly.graph_objects as go
def main() -> None:
    fig = make_subplots(rows=2, cols=1)
    fig.add_trace(go.Scatter(x=[1, 2], y=[1, 2]), row=1, col=1)
    fig.add_trace(go.Bar(x=["A", "B"], y=[1, 2]), row=2, col=1)
    assert len(fig.data) == 2; print("PASS")
if __name__ == "__main__": main()
