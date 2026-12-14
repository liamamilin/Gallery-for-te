"""用 process.cdist 计算两组字符串的成对相似度矩阵（需 numpy）。"""

from rapidfuzz import fuzz, process


def main() -> None:
    queries = ["apple", "banana", "cherry"]
    choices = ["apples", "banan", "grape"]

    print("== cdist 默认 scorer=fuzz.ratio ==")
    matrix = process.cdist(queries, choices)
    print("type:", type(matrix).__name__)
    # numpy.ndarray 或 list-of-lists，统一用下标访问
    rows = len(matrix)
    cols = len(matrix[0])
    print("shape:", rows, "x", cols)
    for i, q in enumerate(queries):
        row = ", ".join(f"{choices[j]}={float(matrix[i][j]):.1f}" for j in range(cols))
        print(f"  {q}: {row}")
    assert rows == 3 and cols == 3
    assert float(matrix[0][0]) > float(matrix[0][2])
    assert float(matrix[1][1]) > float(matrix[1][2])

    print("== 显式指定 WRatio ==")
    matrix_w = process.cdist(queries, choices, scorer=fuzz.WRatio)
    print("apple~apples WRatio =", float(matrix_w[0][0]))
    assert float(matrix_w[0][0]) >= 80.0
    print("PASS")


if __name__ == "__main__":
    main()
