import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
def main() -> None:
    rng = np.random.default_rng(1)
    df = pd.DataFrame({"x1": rng.normal(size=80), "x2": rng.normal(size=80)})
    df["y"] = 0.5 + 1.5 * df["x1"] - 0.7 * df["x2"] + rng.normal(0, 0.1, size=80)
    res = smf.ols("y ~ x1 + x2", data=df).fit(); print(res.rsquared)
    assert res.rsquared > 0.8; print("PASS")
if __name__ == "__main__": main()
