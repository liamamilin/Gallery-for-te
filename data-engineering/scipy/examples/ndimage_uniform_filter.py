import numpy as np
from scipy import ndimage
def main() -> None:
    a = np.zeros((3, 3)); a[1, 1] = 1.0
    b = ndimage.uniform_filter(a, size=3); print(b)
    assert b[1, 1] < 1.0; print("PASS")
if __name__ == "__main__": main()
