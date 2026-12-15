from pathlib import Path
import plotly.express as px
def main() -> None:
    p = Path("_tmp_plot.html"); px.scatter(x=[1, 2], y=[2, 1]).write_html(p, include_plotlyjs="cdn")
    assert p.exists() and p.stat().st_size > 100; p.unlink(); print("PASS")
if __name__ == "__main__": main()
