from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
def main() -> None:
    df = pd.DataFrame({"g": ["A"] * 5 + ["B"] * 5, "score": [70, 75, 80, 85, 90, 60, 65, 70, 72, 78]})
    ax = sns.boxplot(data=df, x="g", y="score"); p = Path("_tmp_sns_box.png")
    ax.figure.savefig(p); plt.close("all"); assert p.exists(); p.unlink(); print("PASS")
if __name__ == "__main__": main()
