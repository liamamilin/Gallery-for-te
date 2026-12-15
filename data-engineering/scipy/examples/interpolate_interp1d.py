import numpy as np
from scipy.interpolate import interp1d
def main() -> None:
    f = interp1d([0, 1, 2], [0.0, 1.0, 2.0], kind="linear")
    v = float(f(1.5)); print(v); assert abs(v - 1.5) < 1e-9; print("PASS")
if __name__ == "__main__": main()
