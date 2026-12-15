import numpy as np
from statsmodels.tsa.arima.model import ARIMA
def main() -> None:
    rng = np.random.default_rng(0); e = rng.normal(size=80); y = np.zeros(80)
    for i in range(1, 80): y[i] = 0.6 * y[i - 1] + e[i]
    res = ARIMA(y, order=(1, 0, 0)).fit(); fc = res.forecast(1); print(fc)
    assert len(fc) == 1; print("PASS")
if __name__ == "__main__": main()
