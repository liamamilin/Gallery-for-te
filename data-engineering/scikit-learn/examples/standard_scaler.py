import numpy as np
from sklearn.preprocessing import StandardScaler
def main() -> None:
    X = np.array([[1.0, 2.0], [3.0, 4.0], [5.0, 6.0]])
    Xs = StandardScaler().fit_transform(X); print(Xs.mean(axis=0))
    assert np.allclose(Xs.mean(axis=0), 0); print("PASS")
if __name__ == "__main__": main()
