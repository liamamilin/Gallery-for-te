from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
def main() -> None:
    plt.figure(); plt.bar(["A", "B", "C"], [3, 7, 2])
    p = Path("_tmp_bar.png"); plt.savefig(p); plt.close(); assert p.exists(); p.unlink(); print("PASS")
if __name__ == "__main__": main()
