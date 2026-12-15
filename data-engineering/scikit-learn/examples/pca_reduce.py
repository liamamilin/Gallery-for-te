from sklearn.datasets import load_iris
from sklearn.decomposition import PCA
def main() -> None:
    X, _ = load_iris(return_X_y=True)
    pca = PCA(n_components=2).fit(X); print(pca.explained_variance_ratio_.sum())
    assert pca.explained_variance_ratio_.sum() > 0.9; print("PASS")
if __name__ == "__main__": main()
