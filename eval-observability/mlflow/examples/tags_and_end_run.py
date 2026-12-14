#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import configure
import mlflow
from mlflow.tracking import MlflowClient

def main():
    configure()
    mlflow.set_experiment("gallery-mlflow")
    with mlflow.start_run(run_name="tags") as run:
        mlflow.set_tags({"stage": "dev", "owner": "gallery"})
        rid = run.info.run_id
    client = MlflowClient()
    data = client.get_run(rid).data
    print("tags=", data.tags)
    assert data.tags.get("stage") == "dev"
    print("OK: set_tags + end_run")

if __name__ == "__main__":
    main()
