import numpy as np
from scipy.signal import savgol_filter
def main() -> None:
    rng = np.random.default_rng(0); x = np.linspace(0, 1, 50); y = x + rng.normal(0, 0.2, size=x.size)
    z = savgol_filter(y, window_length=5, polyorder=2)
    print(y.var(), z.var()); assert z.var() < y.var(); print("PASS")
if __name__ == "__main__": main()
