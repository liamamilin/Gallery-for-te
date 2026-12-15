import numpy as np
import statsmodels.api as sm
def main() -> None:
    rng = np.random.default_rng(0); x = rng.normal(size=100)
    y = (x + rng.normal(scale=0.5, size=100) > 0).astype(float)
    res = sm.Logit(y, sm.add_constant(x)).fit(disp=False)
    p = res.predict([1.0, 0.0])[0]; print(p); assert 0 < p < 1; print("PASS")
if __name__ == "__main__": main()
