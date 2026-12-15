import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from statsmodels.stats.anova import anova_lm
def main() -> None:
    rng = np.random.default_rng(0)
    df = pd.DataFrame({"x1": rng.normal(size=60), "x2": rng.normal(size=60)})
    df["y"] = df["x1"] + 0.01 * rng.normal(size=60)
    m1 = smf.ols("y ~ x1", data=df).fit(); m2 = smf.ols("y ~ x1 + x2", data=df).fit()
    tab = anova_lm(m1, m2); print(tab); assert "Pr(>F)" in tab.columns; print("PASS")
if __name__ == "__main__": main()
