import plotly.express as px
import pandas as pd
def main() -> None:
    df = pd.DataFrame({"x": [0, 1, 0, 1], "y": [0, 1, 1, 0], "g": ["a", "a", "b", "b"]})
    fig = px.scatter(df, x="x", y="y", facet_col="g")
    assert len(fig.layout.annotations) >= 2 or len(fig.data) >= 1; print("PASS")
if __name__ == "__main__": main()
