from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
def main() -> None:
    df = pd.DataFrame({"g": ["A", "A", "B", "B"], "v": [1, 3, 2, 4]})
    ax = sns.barplot(data=df, x="g", y="v", errorbar=None); p = Path("_tmp_sns_bar.png")
    ax.figure.savefig(p); plt.close("all"); assert p.exists(); p.unlink(); print("PASS")
if __name__ == "__main__": main()
