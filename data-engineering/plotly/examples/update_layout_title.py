import plotly.express as px
def main() -> None:
    fig = px.scatter(x=[1, 2], y=[2, 1]); fig.update_layout(title="Demo", template="plotly_white")
    assert fig.layout.title.text == "Demo"; print("PASS")
if __name__ == "__main__": main()
