from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
def main() -> None:
    sns.set_theme(style="ticks")
    df = pd.DataFrame({"x": [0, 1, 0, 1], "y": [0, 1, 1, 0], "g": ["a", "a", "b", "b"]})
    g = sns.FacetGrid(df, col="g"); g.map_dataframe(sns.scatterplot, x="x", y="y")
    p = Path("_tmp_sns_facet.png"); g.savefig(p); plt.close("all"); assert p.exists(); p.unlink(); print("PASS")
if __name__ == "__main__": main()
