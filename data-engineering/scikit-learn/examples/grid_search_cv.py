from sklearn.datasets import load_iris
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV
def main() -> None:
    X, y = load_iris(return_X_y=True)
    gs = GridSearchCV(LogisticRegression(max_iter=300), {"C": [0.1, 1.0, 10.0]}, cv=3)
    gs.fit(X, y); print(gs.best_params_); assert "C" in gs.best_params_; print("PASS")
if __name__ == "__main__": main()
