import numpy as np
def main() -> None:
    a = np.array([-2, 1, 0, 3]); pos = a[a > 0]; print(pos)
    assert np.array_equal(pos, [1, 3]); print("PASS")
if __name__ == "__main__": main()
