from pathlib import Path
import numpy as np
def main() -> None:
    path = Path("_tmp.npy"); a = np.arange(4)
    np.save(path, a); b = np.load(path); path.unlink(missing_ok=True)
    assert np.array_equal(a, b); print("PASS")
if __name__ == "__main__": main()
