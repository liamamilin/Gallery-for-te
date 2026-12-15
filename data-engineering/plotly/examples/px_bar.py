import plotly.express as px
def main() -> None:
    fig = px.bar(x=["A", "B", "C"], y=[3, 1, 2]); assert fig.data[0].type == "bar"; print("PASS")
if __name__ == "__main__": main()
