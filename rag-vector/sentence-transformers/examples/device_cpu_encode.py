"""显式 device='cpu' 编码并确认模型设备。"""
from sentence_transformers import SentenceTransformer

MODEL = "sentence-transformers/all-MiniLM-L6-v2"


def main() -> None:
    model = SentenceTransformer(MODEL, device="cpu")
    dev = next(model.parameters()).device
    print(f"device={dev}")
    assert str(dev).startswith("cpu")
    v = model.encode("cpu only", convert_to_numpy=True)
    assert v.ndim == 1
    print(f"dim={v.shape[0]}")
    print("PASS")


if __name__ == "__main__":
    main()
