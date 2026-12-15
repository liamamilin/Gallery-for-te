import numpy as np
def main() -> None:
    a = np.random.default_rng(0).normal(size=5)
    b = np.random.default_rng(0).normal(size=5)
    print(a); assert np.allclose(a, b); print("PASS")
if __name__ == "__main__": main()
