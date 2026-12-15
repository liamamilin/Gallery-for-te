from sklearn.datasets import load_iris
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix
from sklearn.model_selection import train_test_split
def main() -> None:
    X, y = load_iris(return_X_y=True)
    Xtr, Xte, ytr, yte = train_test_split(X, y, random_state=0, stratify=y)
    pred = LogisticRegression(max_iter=200).fit(Xtr, ytr).predict(Xte)
    cm = confusion_matrix(yte, pred); print(cm); assert cm.shape == (3, 3); print("PASS")
if __name__ == "__main__": main()
