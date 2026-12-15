from scipy.integrate import quad
def main() -> None:
    val, err = quad(lambda x: x * x, 0, 1); print(val, err)
    assert abs(val - 1 / 3) < 1e-8; print("PASS")
if __name__ == "__main__": main()
