import numpy as np
from scipy import stats
def main() -> None:
    rng = np.random.default_rng(0)
    a, b = rng.normal(0, 1, 30), rng.normal(0.2, 1, 30)
    res = stats.ttest_ind(a, b); print(res.statistic, res.pvalue)
    assert 0 <= res.pvalue <= 1; print("PASS")
if __name__ == "__main__": main()
