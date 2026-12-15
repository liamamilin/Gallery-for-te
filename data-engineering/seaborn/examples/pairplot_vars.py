from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
import seaborn as sns
def main() -> None:
    rng = np.random.default_rng(0)
    df = pd.DataFrame({"x": rng.normal(size=30), "y": rng.normal(size=30)})
    g = sns.pairplot(df); p = Path("_tmp_sns_pair.png"); g.savefig(p); plt.close("all")
    assert p.exists(); p.unlink(); print("PASS")
if __name__ == "__main__": main()
