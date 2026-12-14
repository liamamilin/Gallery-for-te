#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import configure
import mlflow

def main():
    configure()
    mlflow.set_experiment("gallery-mlflow")
    out = Path(__file__).resolve().parents[1] / "fixtures" / "tmp_note.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("hello-mlflow\n", encoding="utf-8")
    with mlflow.start_run(run_name="artifact") as run:
        mlflow.log_artifact(str(out), artifact_path="notes")
        arts = mlflow.artifacts.list_artifacts(run_id=run.info.run_id, artifact_path="notes")
        names = [a.path for a in arts]
        print("artifacts=", names)
        assert any("tmp_note.txt" in n for n in names)
    print("OK: log_artifact")

if __name__ == "__main__":
    main()
