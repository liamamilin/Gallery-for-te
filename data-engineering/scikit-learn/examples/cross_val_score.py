from sklearn.datasets import load_iris
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score
def main() -> None:
    X, y = load_iris(return_X_y=True)
    scores = cross_val_score(LogisticRegression(max_iter=200), X, y, cv=5)
    print(scores); assert len(scores) == 5; print("PASS")
if __name__ == "__main__": main()
