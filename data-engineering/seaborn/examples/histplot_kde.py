from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
def main() -> None:
    rng = np.random.default_rng(0)
    ax = sns.histplot(rng.normal(size=100), kde=True); p = Path("_tmp_sns_hist.png")
    ax.figure.savefig(p); plt.close("all"); assert p.exists(); p.unlink(); print("PASS")
if __name__ == "__main__": main()
