from scipy.optimize import minimize
def main() -> None:
    res = minimize(lambda x: (x[0] - 3.0) ** 2, x0=[0.0])
    print(res.x); assert abs(res.x[0] - 3.0) < 1e-5; print("PASS")
if __name__ == "__main__": main()
