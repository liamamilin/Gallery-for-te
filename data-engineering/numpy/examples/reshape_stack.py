import numpy as np
def main() -> None:
    a = np.arange(6).reshape(2, 3); b = np.arange(6, 12).reshape(2, 3)
    m = np.vstack([a, b]); print(m.shape); assert m.shape == (4, 3); print("PASS")
if __name__ == "__main__": main()
