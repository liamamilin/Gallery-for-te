import numpy as np
import statsmodels.api as sm
def main() -> None:
    rng = np.random.default_rng(0); x = np.linspace(0, 1, 50)
    y = 1.0 + 2.0 * x + rng.normal(0, 0.05, size=x.size)
    res = sm.OLS(y, sm.add_constant(x)).fit(); print(res.params)
    assert abs(res.params[1] - 2.0) < 0.2; print("PASS")
if __name__ == "__main__": main()
