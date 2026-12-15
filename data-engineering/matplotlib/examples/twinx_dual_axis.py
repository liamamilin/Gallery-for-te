from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
def main() -> None:
    fig, ax = plt.subplots(); ax.plot([1, 2, 3], [10, 20, 15], color="C0")
    ax2 = ax.twinx(); ax2.plot([1, 2, 3], [3, 2, 4], color="C1")
    p = Path("_tmp_twin.png"); fig.savefig(p); plt.close(fig); assert p.exists(); p.unlink(); print("PASS")
if __name__ == "__main__": main()
