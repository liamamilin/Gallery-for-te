from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
import seaborn as sns
def main() -> None:
    rng = np.random.default_rng(0); df = pd.DataFrame(rng.normal(size=(40, 3)), columns=list("abc"))
    ax = sns.heatmap(df.corr(), annot=True); p = Path("_tmp_sns_hm.png")
    ax.figure.savefig(p); plt.close("all"); assert p.exists(); p.unlink(); print("PASS")
if __name__ == "__main__": main()
