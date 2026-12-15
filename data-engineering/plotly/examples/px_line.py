import plotly.express as px
def main() -> None:
    fig = px.line(x=[1, 2, 3], y=[1, 3, 2]); assert len(fig.data) == 1; print("PASS")
if __name__ == "__main__": main()
