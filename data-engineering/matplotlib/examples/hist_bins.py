from pathlib import Path
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
def main() -> None:
    rng = np.random.default_rng(0)
    plt.figure(); plt.hist(rng.normal(size=200), bins=15)
    p = Path("_tmp_hist.png"); plt.savefig(p); plt.close(); assert p.exists(); p.unlink(); print("PASS")
if __name__ == "__main__": main()
