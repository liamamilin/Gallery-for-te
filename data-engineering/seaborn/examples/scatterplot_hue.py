from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
def main() -> None:
    df = pd.DataFrame({"x": [0, 1, 0, 1], "y": [0, 1, 1, 0], "cat": ["a", "a", "b", "b"]})
    ax = sns.scatterplot(data=df, x="x", y="y", hue="cat"); p = Path("_tmp_sns_sc.png")
    ax.figure.savefig(p); plt.close("all"); assert p.exists(); p.unlink(); print("PASS")
if __name__ == "__main__": main()
