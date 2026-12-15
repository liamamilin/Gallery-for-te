import plotly.express as px
def main() -> None:
    fig = px.scatter(x=[0, 1, 2], y=[0, 1, 0]); print(len(fig.data))
    assert len(fig.data) == 1; print("PASS")
if __name__ == "__main__": main()
