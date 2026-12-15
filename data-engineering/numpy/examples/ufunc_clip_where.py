import numpy as np
def main() -> None:
    a = np.array([-0.2, 0.5, 1.7]); b = np.clip(a, 0, 1)
    flag = np.where(b >= 1, "hi", "ok"); print(b, flag)
    assert b.max() == 1.0 and flag[-1] == "hi"; print("PASS")
if __name__ == "__main__": main()
