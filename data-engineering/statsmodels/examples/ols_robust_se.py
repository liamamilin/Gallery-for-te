import numpy as np
import statsmodels.api as sm
def main() -> None:
    rng = np.random.default_rng(0); x = rng.normal(size=100); y = 1 + 2 * x + (0.5 + x) * rng.normal(size=100)
    res = sm.OLS(y, sm.add_constant(x)).fit(); rob = res.get_robustcov_results(cov_type="HC3")
    print(rob.bse); assert rob.bse.shape == res.bse.shape; print("PASS")
if __name__ == "__main__": main()
