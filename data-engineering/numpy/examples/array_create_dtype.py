import numpy as np
def main() -> None:
    a = np.array([1, 2, 3], dtype=np.float64); print(a.dtype, a)
    assert a.dtype == np.float64 and a.sum() == 6.0; print("PASS")
if __name__ == "__main__": main()
