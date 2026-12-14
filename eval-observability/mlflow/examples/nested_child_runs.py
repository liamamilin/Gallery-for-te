#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import configure
import mlflow

def main():
    configure()
    mlflow.set_experiment("gallery-mlflow")
    with mlflow.start_run(run_name="parent") as parent:
        mlflow.log_param("grid", "lr")
        child_ids = []
        for lr in (0.1, 0.01):
            with mlflow.start_run(run_name=f"child-lr-{lr}", nested=True) as child:
                mlflow.log_param("lr", lr)
                mlflow.log_metric("score", 1.0 - lr)
                child_ids.append(child.info.run_id)
        print("parent=", parent.info.run_id)
        print("children=", child_ids)
        assert len(child_ids) == 2
    print("OK: nested child runs")

if __name__ == "__main__":
    main()
