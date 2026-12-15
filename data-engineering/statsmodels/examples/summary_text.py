import numpy as np
import statsmodels.api as sm
def main() -> None:
    x = np.linspace(0, 1, 30); y = 1 + x
    text = sm.OLS(y, sm.add_constant(x)).fit().summary().as_text()
    print(text.splitlines()[0]); assert "Dep. Variable" in text; print("PASS")
if __name__ == "__main__": main()
