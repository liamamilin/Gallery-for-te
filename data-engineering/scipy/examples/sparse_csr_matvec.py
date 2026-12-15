import numpy as np
from scipy import sparse
def main() -> None:
    m = sparse.csr_matrix([[1, 0], [0, 0]]); y = m @ np.array([1.0, 2.0])
    print(y); assert np.allclose(y, [1.0, 0.0]); print("PASS")
if __name__ == "__main__": main()
