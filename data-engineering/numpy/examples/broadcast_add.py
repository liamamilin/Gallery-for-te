import numpy as np
def main() -> None:
    m = np.zeros((3, 3)); v = np.array([1.0, 2.0, 3.0]); out = m + v
    print(out); assert np.allclose(out[0], [1, 2, 3]); print("PASS")
if __name__ == "__main__": main()
