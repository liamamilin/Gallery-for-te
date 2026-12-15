from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
def main() -> None:
    fig, axes = plt.subplots(2, 1, sharex=True)
    axes[0].plot([1, 2, 3], [1, 4, 9]); axes[1].plot([1, 2, 3], [1, 2, 3])
    p = Path("_tmp_sub.png"); fig.savefig(p); plt.close(fig); assert p.exists(); p.unlink(); print("PASS")
if __name__ == "__main__": main()
