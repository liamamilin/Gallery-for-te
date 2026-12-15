from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
def main() -> None:
    df = pd.DataFrame({"x": [1, 1, 2, 2], "y": [1, 2, 2, 3]})
    ax = sns.lineplot(data=df, x="x", y="y", errorbar=None); p = Path("_tmp_sns_ln.png")
    ax.figure.savefig(p); plt.close("all"); assert p.exists(); p.unlink(); print("PASS")
if __name__ == "__main__": main()
