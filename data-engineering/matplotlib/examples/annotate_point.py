from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
def main() -> None:
    y = [1, 5, 2]; fig, ax = plt.subplots(); ax.plot([0, 1, 2], y)
    ax.annotate("peak", xy=(1, 5), xytext=(1.2, 5.5), arrowprops=dict(arrowstyle="->"))
    p = Path("_tmp_ann.png"); fig.savefig(p); plt.close(fig); assert p.exists(); p.unlink(); print("PASS")
if __name__ == "__main__": main()
