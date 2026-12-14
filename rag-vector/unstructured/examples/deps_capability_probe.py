"""探测 unstructured 可选能力（pdf/html/text）是否可导入。"""
import importlib


def probe(mod: str) -> str:
    try:
        importlib.import_module(mod)
        return "ok"
    except Exception as e:
        return f"missing:{type(e).__name__}"


def main() -> None:
    mods = {
        "text": "unstructured.partition.text",
        "html": "unstructured.partition.html",
        "pdf": "unstructured.partition.pdf",
        "chunk": "unstructured.chunking.title",
        "clean": "unstructured.cleaners.core",
    }
    results = {k: probe(v) for k, v in mods.items()}
    print(results)
    assert results["text"] == "ok"
    assert results["html"] == "ok"
    print("PASS")


if __name__ == "__main__":
    main()
