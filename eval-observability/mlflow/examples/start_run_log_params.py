#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import configure
import mlflow

def main():
    configure()
    mlflow.set_experiment("gallery-mlflow")
    with mlflow.start_run(run_name="log-params") as run:
        mlflow.log_param("lr", 0.01)
        mlflow.log_param("batch", 32)
        mlflow.log_metric("loss", 0.42)
        mlflow.log_metric("acc", 0.91, step=1)
        print("run_id=", run.info.run_id)
        print("params=", mlflow.get_run(run.info.run_id).data.params)
    print("OK: start_run + log_param/metric")

if __name__ == "__main__":
    main()
