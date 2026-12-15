from sklearn.datasets import load_wine
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
def main() -> None:
    X, y = load_wine(return_X_y=True)
    Xtr, Xte, ytr, yte = train_test_split(X, y, random_state=0)
    pred = RandomForestClassifier(n_estimators=20, random_state=0).fit(Xtr, ytr).predict(Xte)
    print(pred[:5]); assert len(pred) == len(yte); print("PASS")
if __name__ == "__main__": main()
