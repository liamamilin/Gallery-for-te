import numpy as np
from scipy.spatial.distance import pdist, squareform
def main() -> None:
    X = np.array([[0.0, 0.0], [1.0, 0.0], [0.0, 1.0]])
    D = squareform(pdist(X, metric="euclidean")); print(D)
    assert abs(D[0, 1] - 1.0) < 1e-9; print("PASS")
if __name__ == "__main__": main()
