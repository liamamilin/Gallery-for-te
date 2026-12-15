from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
def main() -> None:
    plt.figure(); plt.scatter([0, 1], [0, 1], c="C0"); plt.scatter([0, 1], [1, 0], c="C1")
    p = Path("_tmp_sc.png"); plt.savefig(p); plt.close(); assert p.stat().st_size > 0; p.unlink(); print("PASS")
if __name__ == "__main__": main()
