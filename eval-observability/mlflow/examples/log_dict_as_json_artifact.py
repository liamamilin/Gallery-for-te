#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import configure
import mlflow

def main():
    configure()
    mlflow.set_experiment("gallery-mlflow")
    with mlflow.start_run(run_name="dict-json") as run:
        mlflow.log_dict({"prompt": "你好", "temp": 0.2}, "config.json")
        arts = mlflow.artifacts.list_artifacts(run_id=run.info.run_id)
        print("artifacts=", [a.path for a in arts])
        assert any(a.path.endswith("config.json") for a in arts)
    print("OK: log_dict → config.json")

if __name__ == "__main__":
    main()
