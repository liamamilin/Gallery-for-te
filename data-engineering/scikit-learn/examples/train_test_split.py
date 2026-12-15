from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
def main() -> None:
    X, y = load_iris(return_X_y=True)
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, random_state=0, stratify=y)
    print(len(Xte)); assert len(Xte) == 38; print("PASS")
if __name__ == "__main__": main()
