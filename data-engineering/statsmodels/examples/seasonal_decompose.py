import numpy as np
from statsmodels.tsa.seasonal import seasonal_decompose
def main() -> None:
    t = np.arange(40); y = 0.1 * t + np.sin(2 * np.pi * t / 4) + 0.01
    res = seasonal_decompose(y, period=4, model="additive")
    print(res.seasonal[:4]); assert np.nanmax(np.abs(res.seasonal)) > 0; print("PASS")
if __name__ == "__main__": main()
