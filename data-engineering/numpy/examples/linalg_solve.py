import numpy as np
def main() -> None:
    A = np.array([[2.0, 0.0], [0.0, 1.0]]); b = np.array([2.0, 2.0])
    x = np.linalg.solve(A, b); print(x); assert np.allclose(x, [1.0, 2.0]); print("PASS")
if __name__ == "__main__": main()
