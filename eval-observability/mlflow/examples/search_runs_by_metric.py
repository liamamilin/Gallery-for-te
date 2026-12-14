#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import configure
import mlflow
from mlflow.tracking import MlflowClient

def main():
    configure()
    mlflow.set_experiment("gallery-mlflow-search")
    for i, acc in enumerate((0.7, 0.85, 0.92)):
        with mlflow.start_run(run_name=f"cand-{i}"):
            mlflow.log_metric("acc", acc)
            mlflow.log_param("i", i)
    exp = mlflow.get_experiment_by_name("gallery-mlflow-search")
    df = mlflow.search_runs(experiment_ids=[exp.experiment_id], order_by=["metrics.acc DESC"], max_results=3)
    print(df[["run_id", "metrics.acc"]].to_string(index=False))
    assert float(df.iloc[0]["metrics.acc"]) >= 0.9
    print("OK: search_runs 按 metric 排序")

if __name__ == "__main__":
    main()
