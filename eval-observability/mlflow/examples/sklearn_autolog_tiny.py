#!/usr/bin/env python3
"""用 sklearn 小模型演示 mlflow.sklearn.autolog（不启 UI）。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import configure
import mlflow
import mlflow.sklearn
from sklearn.datasets import load_iris
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split

def main():
    configure()
    mlflow.set_experiment("gallery-mlflow-autolog")
    X, y = load_iris(return_X_y=True)
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.3, random_state=0)
    mlflow.sklearn.autolog(log_models=False)
    with mlflow.start_run(run_name="iris-lr") as run:
        clf = LogisticRegression(max_iter=200)
        clf.fit(Xtr, ytr)
        score = float(clf.score(Xte, yte))
        print("score=", score)
        print("run_id=", run.info.run_id)
        assert score > 0.8
    print("OK: sklearn.autolog 记录指标")

if __name__ == "__main__":
    main()
