from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
def main() -> None:
    x = list(range(6)); y = [i * i for i in x]
    plt.figure(); plt.plot(x, y); path = Path("_tmp_line.png"); plt.savefig(path); plt.close()
    assert path.exists() and path.stat().st_size > 0; path.unlink(); print("PASS")
if __name__ == "__main__": main()
