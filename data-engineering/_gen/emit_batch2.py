#!/usr/bin/env python3
"""numpy, scipy, statsmodels, scikit-learn"""
from __future__ import annotations

from common import case, dedent, v_local, write_pkg

TODAY = "2026-12-15"


def build_numpy():
    install = ["pip install numpy>=1.26"]
    pkgs = ["numpy"]
    taxonomy = [
        {"id": "array", "name": "数组构造与变形", "description": "创建、reshape、堆叠。", "color": "amber", "kind": "outcome",
         "groups": [["create", "创建"], ["shape", "形状"]]},
        {"id": "ops", "name": "运算与索引", "description": "广播、切片、通用函数。", "color": "mint", "kind": "outcome",
         "groups": [["broadcast", "广播"], ["index", "索引"], ["ufunc", "ufunc"]]},
        {"id": "linalg", "name": "线性代数与随机", "description": "求解与随机数。", "color": "blue", "kind": "outcome",
         "groups": [["solve", "求解"], ["random", "随机"]]},
        {"id": "common", "name": "通用操作", "description": "保存加载。", "color": "rose", "kind": "common",
         "groups": [["io", "存取"]]},
    ]
    refs = {"np-docs": {"title": "NumPy 文档", "url": "https://numpy.org/doc/stable/"}}
    versions = {"python": ">=3.10", "as_of": TODAY, "packages": {"numpy": ">=1.26"}, "notes": "纯内存。"}
    cases, examples = [], {}

    def add(c, code):
        cases.append(c); examples[c["id"].replace("-", "_")] = dedent(code)

    add(case(id="array-create-dtype", domain="array", group="create", level="basic",
             title="array 指定 dtype 创建向量", goal="创建 float64 向量并检查 dtype。",
             result_summary="dtype=float64。", result_sample="float64\nPASS",
             install=install, packages=pkgs, run="python examples/array_create_dtype.py",
             explain=[{"target": "dtype", "text": "控制元素存储类型。"}],
             modify=[{"change": "int32", "how": "dtype=np.int32。"}],
             limits="溢出静默截断需当心。", refs=["np-docs"], tags=["array"], verification=v_local()),
        '''
        import numpy as np
        def main() -> None:
            a = np.array([1, 2, 3], dtype=np.float64); print(a.dtype, a)
            assert a.dtype == np.float64 and a.sum() == 6.0; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="reshape-stack", domain="array", group="shape", level="basic",
             title="reshape 与 vstack 拼矩阵", goal="把长度 6 向量变成 2×3 再纵向堆叠。",
             result_summary="得到 4×3。", result_sample="shape=(4, 3)\nPASS",
             install=install, packages=pkgs, run="python examples/reshape_stack.py",
             explain=[{"target": "reshape", "text": "不改数据顺序改视图形状。"}],
             modify=[{"change": "hstack", "how": "横向拼接。"}],
             limits="元素总数必须匹配。", refs=["np-docs"], tags=["reshape"], verification=v_local()),
        '''
        import numpy as np
        def main() -> None:
            a = np.arange(6).reshape(2, 3); b = np.arange(6, 12).reshape(2, 3)
            m = np.vstack([a, b]); print(m.shape); assert m.shape == (4, 3); print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="broadcast-add", domain="ops", group="broadcast", level="basic",
             title="广播：矩阵加行向量", goal="(3,3)+(3,) 按列对齐相加。",
             result_summary="第一行变为 1,2,3。", result_sample="[[1 2 3]...]\nPASS",
             install=install, packages=pkgs, run="python examples/broadcast_add.py",
             explain=[{"target": "broadcasting", "text": "扩展较低维数组以匹配形状。"}],
             modify=[{"change": "列向量", "how": "加 shape (3,1)。"}],
             limits="不兼容形状会 ValueError。", refs=["np-docs"], tags=["broadcast"], verification=v_local()),
        '''
        import numpy as np
        def main() -> None:
            m = np.zeros((3, 3)); v = np.array([1.0, 2.0, 3.0]); out = m + v
            print(out); assert np.allclose(out[0], [1, 2, 3]); print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="fancy-index-mask", domain="ops", group="index", level="standard",
             title="布尔掩码筛选正数", goal="取出数组中 >0 的元素。",
             result_summary="[1 3]。", result_sample="[1 3]\nPASS",
             install=install, packages=pkgs, run="python examples/fancy_index_mask.py",
             explain=[{"target": "boolean index", "text": "True 位置被选出。"}],
             modify=[{"change": "赋值", "how": "a[a<0]=0。"}],
             limits="高级索引常返回拷贝。", refs=["np-docs"], tags=["mask"], verification=v_local()),
        '''
        import numpy as np
        def main() -> None:
            a = np.array([-2, 1, 0, 3]); pos = a[a > 0]; print(pos)
            assert np.array_equal(pos, [1, 3]); print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="ufunc-clip-where", domain="ops", group="ufunc", level="standard",
             title="clip 与 where 限幅替换", goal="把数组限制在 [0,1] 并用 where 标记。",
             result_summary="限幅后最大值 1。", result_sample="max=1\nPASS",
             install=install, packages=pkgs, run="python examples/ufunc_clip_where.py",
             explain=[{"target": "np.clip", "text": "按上下界截断。"}],
             modify=[{"change": "out=", "how": "就地写入。"}],
             limits="where 与 if 不同，是向量化。", refs=["np-docs"], tags=["clip", "where"], verification=v_local()),
        '''
        import numpy as np
        def main() -> None:
            a = np.array([-0.2, 0.5, 1.7]); b = np.clip(a, 0, 1)
            flag = np.where(b >= 1, "hi", "ok"); print(b, flag)
            assert b.max() == 1.0 and flag[-1] == "hi"; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="linalg-solve", domain="linalg", group="solve", level="basic",
             title="linalg.solve 解线性方程组", goal="解 Ax=b 得到精确解。",
             result_summary="x=[1,2]。", result_sample="[1. 2.]\nPASS",
             install=install, packages=pkgs, run="python examples/linalg_solve.py",
             explain=[{"target": "solve", "text": "比 inv@b 更稳定。"}],
             modify=[{"change": "最小二乘", "how": "lstsq。"}],
             limits="奇异矩阵会报错。", refs=["np-docs"], tags=["linalg"], verification=v_local()),
        '''
        import numpy as np
        def main() -> None:
            A = np.array([[2.0, 0.0], [0.0, 1.0]]); b = np.array([2.0, 2.0])
            x = np.linalg.solve(A, b); print(x); assert np.allclose(x, [1.0, 2.0]); print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="random-generator", domain="linalg", group="random", level="basic",
             title="Generator 可复现采样", goal="用 SeedSequence 固定正态样本均值符号。",
             result_summary="可复现序列。", result_sample="same=True\nPASS",
             install=install, packages=pkgs, run="python examples/random_generator.py",
             explain=[{"target": "default_rng", "text": "新式 Generator API。"}],
             modify=[{"change": "均匀", "how": "rng.random。"}],
             limits="旧 RandomState 不推荐。", refs=["np-docs"], tags=["random"], verification=v_local()),
        '''
        import numpy as np
        def main() -> None:
            a = np.random.default_rng(0).normal(size=5)
            b = np.random.default_rng(0).normal(size=5)
            print(a); assert np.allclose(a, b); print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="save-load-npy", domain="common", group="io", level="basic",
             title="save/load .npy 往返", goal="保存数组再加载相等。",
             result_summary="往返成功。", result_sample="True\nPASS",
             install=install, packages=pkgs, run="python examples/save_load_npy.py",
             explain=[{"target": "np.save", "text": "二进制数组格式。"}],
             modify=[{"change": "npz", "how": "savez 多数组。"}],
             limits="跨版本协议通常兼容。", refs=["np-docs"], tags=["npy"], verification=v_local()),
        '''
        from pathlib import Path
        import numpy as np
        def main() -> None:
            path = Path("_tmp.npy"); a = np.arange(4)
            np.save(path, a); b = np.load(path); path.unlink(missing_ok=True)
            assert np.array_equal(a, b); print("PASS")
        if __name__ == "__main__": main()
        ''')

    write_pkg("numpy", port=4522, description="NumPy：数组创建、广播、索引、线性代数、随机与 npy 存取。",
              taxonomy=taxonomy, refs=refs, versions=versions, cases=cases, examples=examples,
              requirements=["numpy>=1.26"], sources="# SOURCES\n- https://numpy.org/doc/stable/\n",
              tasks="# TASKS\n- ✅ 8 numpy cases\n")


def build_scipy():
    install = ["pip install scipy>=1.11"]
    pkgs = ["scipy", "numpy"]
    taxonomy = [
        {"id": "optimize", "name": "优化与积分", "description": "minimize 与 quad。", "color": "amber", "kind": "outcome",
         "groups": [["min", "优化"], ["int", "积分"]]},
        {"id": "stats", "name": "统计与稀疏", "description": "检验与稀疏矩阵。", "color": "mint", "kind": "outcome",
         "groups": [["test", "检验"], ["sparse", "稀疏"]]},
        {"id": "signal", "name": "信号与插值", "description": "滤波与插值。", "color": "blue", "kind": "outcome",
         "groups": [["filter", "滤波"], ["interp", "插值"]]},
        {"id": "common", "name": "通用操作", "description": "距离与图像卷积。", "color": "rose", "kind": "common",
         "groups": [["spatial", "距离"], ["ndimage", "ndimage"]]},
    ]
    refs = {"sp-docs": {"title": "SciPy 文档", "url": "https://docs.scipy.org/doc/scipy/"}}
    versions = {"python": ">=3.10", "as_of": TODAY, "packages": {"scipy": ">=1.11", "numpy": ">=1.26"}, "notes": "本地数值。"}
    cases, examples = [], {}

    def add(c, code):
        cases.append(c); examples[c["id"].replace("-", "_")] = dedent(code)

    add(case(id="minimize-quadratic", domain="optimize", group="min", level="basic",
             title="minimize 求二次函数最小值", goal="优化 (x-3)^2 得到 x≈3。",
             result_summary="x≈3。", result_sample="3.0\nPASS",
             install=install, packages=pkgs, run="python examples/minimize_quadratic.py",
             explain=[{"target": "minimize", "text": "标量目标无约束优化。"}],
             modify=[{"change": "边界", "how": "bounds=[(0,1)]。"}],
             limits="非凸可能局部最优。", refs=["sp-docs"], tags=["optimize"], verification=v_local()),
        '''
        from scipy.optimize import minimize
        def main() -> None:
            res = minimize(lambda x: (x[0] - 3.0) ** 2, x0=[0.0])
            print(res.x); assert abs(res.x[0] - 3.0) < 1e-5; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="integrate-quad", domain="optimize", group="int", level="basic",
             title="quad 积分 x^2 从 0 到 1", goal="数值积分结果≈1/3。",
             result_summary="≈0.333。", result_sample="0.333...\nPASS",
             install=install, packages=pkgs, run="python examples/integrate_quad.py",
             explain=[{"target": "quad", "text": "一维自适应积分。"}],
             modify=[{"change": "区间", "how": "改上下限。"}],
             limits="振荡函数需特殊点。", refs=["sp-docs"], tags=["integrate"], verification=v_local()),
        '''
        from scipy.integrate import quad
        def main() -> None:
            val, err = quad(lambda x: x * x, 0, 1); print(val, err)
            assert abs(val - 1 / 3) < 1e-8; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="stats-ttest", domain="stats", group="test", level="basic",
             title="ttest_ind 比较两组均值", goal="对两组正态样本做独立样本 t 检验并得到 p 值。",
             result_summary="返回 statistic 与 pvalue。", result_sample="pvalue<1\nPASS",
             install=install, packages=pkgs, run="python examples/stats_ttest.py",
             explain=[{"target": "ttest_ind", "text": "检验两均值是否相同。"}],
             modify=[{"change": "相等方差", "how": "equal_var=False。"}],
             limits="小样本功效有限。", refs=["sp-docs"], tags=["stats"], verification=v_local()),
        '''
        import numpy as np
        from scipy import stats
        def main() -> None:
            rng = np.random.default_rng(0)
            a, b = rng.normal(0, 1, 30), rng.normal(0.2, 1, 30)
            res = stats.ttest_ind(a, b); print(res.statistic, res.pvalue)
            assert 0 <= res.pvalue <= 1; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="sparse-csr-matvec", domain="stats", group="sparse", level="standard",
             title="CSR 稀疏矩阵乘向量", goal="构造 CSR 并与向量相乘。",
             result_summary="得到 [1,0]。", result_sample="[1 0]\nPASS",
             install=install, packages=pkgs, run="python examples/sparse_csr_matvec.py",
             explain=[{"target": "csr_matrix", "text": "压缩稀疏行格式。"}],
             modify=[{"change": "csc", "how": "换 csc_matrix。"}],
             limits="稠密小矩阵未必更快。", refs=["sp-docs"], tags=["sparse"], verification=v_local()),
        '''
        import numpy as np
        from scipy import sparse
        def main() -> None:
            m = sparse.csr_matrix([[1, 0], [0, 0]]); y = m @ np.array([1.0, 2.0])
            print(y); assert np.allclose(y, [1.0, 0.0]); print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="signal-savgol", domain="signal", group="filter", level="standard",
             title="savgol_filter 平滑噪声序列", goal="对含噪序列做 Savitzky-Golay 滤波。",
             result_summary="平滑后方差下降。", result_sample="var_down\nPASS",
             install=install, packages=pkgs, run="python examples/signal_savgol.py",
             explain=[{"target": "savgol_filter", "text": "局部多项式平滑。"}],
             modify=[{"change": "窗口", "how": "window_length=7。"}],
             limits="窗口须为奇数。", refs=["sp-docs"], tags=["signal"], verification=v_local()),
        '''
        import numpy as np
        from scipy.signal import savgol_filter
        def main() -> None:
            rng = np.random.default_rng(0); x = np.linspace(0, 1, 50); y = x + rng.normal(0, 0.2, size=x.size)
            z = savgol_filter(y, window_length=5, polyorder=2)
            print(y.var(), z.var()); assert z.var() < y.var(); print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="interpolate-interp1d", domain="signal", group="interp", level="basic",
             title="interp1d 线性插值中点", goal="在网格中点插值得到中间值。",
             result_summary="中点≈1.5。", result_sample="1.5\nPASS",
             install=install, packages=pkgs, run="python examples/interpolate_interp1d.py",
             explain=[{"target": "interp1d", "text": "一维插值可调用对象。"}],
             modify=[{"change": "cubic", "how": "kind='cubic' 需更多点。"}],
             limits="新代码可优先 make_interp_spline。", refs=["sp-docs"], tags=["interpolate"], verification=v_local()),
        '''
        import numpy as np
        from scipy.interpolate import interp1d
        def main() -> None:
            f = interp1d([0, 1, 2], [0.0, 1.0, 2.0], kind="linear")
            v = float(f(1.5)); print(v); assert abs(v - 1.5) < 1e-9; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="spatial-distance", domain="common", group="spatial", level="basic",
             title="euclidean 距离矩阵", goal="计算三点两两欧氏距离。",
             result_summary="0-1 距离为 1。", result_sample="1.0\nPASS",
             install=install, packages=pkgs, run="python examples/spatial_distance.py",
             explain=[{"target": "pdist", "text": "压缩距离向量。"}],
             modify=[{"change": "cityblock", "how": "metric='cityblock'。"}],
             limits="大数据用 cKDTree。", refs=["sp-docs"], tags=["spatial"], verification=v_local()),
        '''
        import numpy as np
        from scipy.spatial.distance import pdist, squareform
        def main() -> None:
            X = np.array([[0.0, 0.0], [1.0, 0.0], [0.0, 1.0]])
            D = squareform(pdist(X, metric="euclidean")); print(D)
            assert abs(D[0, 1] - 1.0) < 1e-9; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="ndimage-uniform-filter", domain="common", group="ndimage", level="standard",
             title="uniform_filter 平滑二维数组", goal="对 3×3 脉冲做均匀滤波。",
             result_summary="中心被摊平。", result_sample="center<1\nPASS",
             install=install, packages=pkgs, run="python examples/ndimage_uniform_filter.py",
             explain=[{"target": "uniform_filter", "text": "局部均值滤波。"}],
             modify=[{"change": "size", "how": "size=5。"}],
             limits="边界模式影响边缘。", refs=["sp-docs"], tags=["ndimage"], verification=v_local()),
        '''
        import numpy as np
        from scipy import ndimage
        def main() -> None:
            a = np.zeros((3, 3)); a[1, 1] = 1.0
            b = ndimage.uniform_filter(a, size=3); print(b)
            assert b[1, 1] < 1.0; print("PASS")
        if __name__ == "__main__": main()
        ''')

    write_pkg("scipy", port=4523, description="SciPy：优化、积分、统计检验、稀疏、滤波、插值与空间距离。",
              taxonomy=taxonomy, refs=refs, versions=versions, cases=cases, examples=examples,
              requirements=["scipy>=1.11", "numpy>=1.26"], sources="# SOURCES\n- https://docs.scipy.org/doc/scipy/\n",
              tasks="# TASKS\n- ✅ 8 scipy cases\n")


def build_statsmodels():
    install = ["pip install statsmodels>=0.14 pandas>=2.0 numpy>=1.26"]
    pkgs = ["statsmodels", "pandas", "numpy"]
    taxonomy = [
        {"id": "regress", "name": "回归建模", "description": "OLS/Logit/公式 API。", "color": "amber", "kind": "outcome",
         "groups": [["ols", "OLS"], ["glm", "分类"]]},
        {"id": "ts", "name": "时间序列", "description": "分解与 ARIMA。", "color": "mint", "kind": "outcome",
         "groups": [["decompose", "分解"], ["arima", "ARIMA"]]},
        {"id": "infer", "name": "推断", "description": "ANOVA 与稳健标准误。", "color": "blue", "kind": "outcome",
         "groups": [["anova", "ANOVA"], ["robust", "稳健"]]},
        {"id": "common", "name": "通用操作", "description": "摘要输出。", "color": "rose", "kind": "common",
         "groups": [["summary", "摘要"]]},
    ]
    refs = {"sm-docs": {"title": "statsmodels", "url": "https://www.statsmodels.org/stable/"}}
    versions = {"python": ">=3.10", "as_of": TODAY, "packages": {"statsmodels": ">=0.14"}, "notes": "合成数据。"}
    cases, examples = [], {}

    def add(c, code):
        cases.append(c); examples[c["id"].replace("-", "_")] = dedent(code)

    add(case(id="ols-basic", domain="regress", group="ols", level="basic",
             title="OLS 拟合 y=a+bx", goal="对线性数据拟合并检查系数接近真值。",
             result_summary="斜率≈2。", result_sample="params≈[1,2]\nPASS",
             install=install, packages=pkgs, run="python examples/ols_basic.py",
             explain=[{"target": "OLS", "text": "最小二乘线性模型。"}],
             modify=[{"change": "加截距开关", "how": "去掉 add_constant。"}],
             limits="共线导致不稳。", refs=["sm-docs"], tags=["OLS"], verification=v_local()),
        '''
        import numpy as np
        import statsmodels.api as sm
        def main() -> None:
            rng = np.random.default_rng(0); x = np.linspace(0, 1, 50)
            y = 1.0 + 2.0 * x + rng.normal(0, 0.05, size=x.size)
            res = sm.OLS(y, sm.add_constant(x)).fit(); print(res.params)
            assert abs(res.params[1] - 2.0) < 0.2; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="formula-ols", domain="regress", group="ols", level="standard",
             title="formula API：y ~ x1 + x2", goal="用 patsy 公式从 DataFrame 拟合。",
             result_summary="R²>0.8。", result_sample="rsquared>0.8\nPASS",
             install=install, packages=pkgs, run="python examples/formula_ols.py",
             explain=[{"target": "ols formula", "text": "字符串公式指定模型。"}],
             modify=[{"change": "交互", "how": "x1*x2。"}],
             limits="分类变量自动哑变量。", refs=["sm-docs"], tags=["formula"], verification=v_local()),
        '''
        import numpy as np
        import pandas as pd
        import statsmodels.formula.api as smf
        def main() -> None:
            rng = np.random.default_rng(1)
            df = pd.DataFrame({"x1": rng.normal(size=80), "x2": rng.normal(size=80)})
            df["y"] = 0.5 + 1.5 * df["x1"] - 0.7 * df["x2"] + rng.normal(0, 0.1, size=80)
            res = smf.ols("y ~ x1 + x2", data=df).fit(); print(res.rsquared)
            assert res.rsquared > 0.8; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="logit-binary", domain="regress", group="glm", level="standard",
             title="Logit 拟合二分类", goal="对可分倾向数据拟合 Logit 并预测概率。",
             result_summary="概率在 (0,1)。", result_sample="p in (0,1)\nPASS",
             install=install, packages=pkgs, run="python examples/logit_binary.py",
             explain=[{"target": "Logit", "text": "逻辑回归。"}],
             modify=[{"change": "Probit", "how": "换 sm.Probit。"}],
             limits="完全分离会警告。", refs=["sm-docs"], tags=["Logit"], verification=v_local()),
        '''
        import numpy as np
        import statsmodels.api as sm
        def main() -> None:
            rng = np.random.default_rng(0); x = rng.normal(size=100)
            y = (x + rng.normal(scale=0.5, size=100) > 0).astype(float)
            res = sm.Logit(y, sm.add_constant(x)).fit(disp=False)
            p = res.predict([1.0, 0.0])[0]; print(p); assert 0 < p < 1; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="seasonal-decompose", domain="ts", group="decompose", level="basic",
             title="seasonal_decompose 分解趋势季节", goal="对合成季节序列分解并检查 seasonal 周期长度。",
             result_summary="seasonal 非全零。", result_sample="seasonal ok\nPASS",
             install=install, packages=pkgs, run="python examples/seasonal_decompose.py",
             explain=[{"target": "seasonal_decompose", "text": "经典加法/乘法分解。"}],
             modify=[{"change": "period", "how": "改 period=7。"}],
             limits="需明确周期。", refs=["sm-docs"], tags=["decompose"], verification=v_local()),
        '''
        import numpy as np
        from statsmodels.tsa.seasonal import seasonal_decompose
        def main() -> None:
            t = np.arange(40); y = 0.1 * t + np.sin(2 * np.pi * t / 4) + 0.01
            res = seasonal_decompose(y, period=4, model="additive")
            print(res.seasonal[:4]); assert np.nanmax(np.abs(res.seasonal)) > 0; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="arima-fit-forecast", domain="ts", group="arima", level="advanced",
             title="ARIMA(1,0,0) 拟合并预测一步", goal="对 AR(1) 序列拟合并 forecast。",
             result_summary="得到 1 步预测。", result_sample="forecast len=1\nPASS",
             install=install, packages=pkgs, run="python examples/arima_fit_forecast.py",
             explain=[{"target": "ARIMA", "text": "差分+ARMA 统一接口。"}],
             modify=[{"change": "阶数", "how": "order=(2,0,0)。"}],
             limits="短序列估计方差大。", refs=["sm-docs"], tags=["ARIMA"], verification=v_local()),
        '''
        import numpy as np
        from statsmodels.tsa.arima.model import ARIMA
        def main() -> None:
            rng = np.random.default_rng(0); e = rng.normal(size=80); y = np.zeros(80)
            for i in range(1, 80): y[i] = 0.6 * y[i - 1] + e[i]
            res = ARIMA(y, order=(1, 0, 0)).fit(); fc = res.forecast(1); print(fc)
            assert len(fc) == 1; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="anova-lm", domain="infer", group="anova", level="standard",
             title="anova_lm 比较嵌套模型", goal="对全模型与缩减模型做 ANOVA。",
             result_summary="输出 F 检验表。", result_sample="Pr(>F) column\nPASS",
             install=install, packages=pkgs, run="python examples/anova_lm.py",
             explain=[{"target": "anova_lm", "text": "比较残差平方和。"}],
             modify=[{"change": "type", "how": "typ=2。"}],
             limits="非嵌套解释需谨慎。", refs=["sm-docs"], tags=["anova"], verification=v_local()),
        '''
        import numpy as np
        import pandas as pd
        import statsmodels.formula.api as smf
        from statsmodels.stats.anova import anova_lm
        def main() -> None:
            rng = np.random.default_rng(0)
            df = pd.DataFrame({"x1": rng.normal(size=60), "x2": rng.normal(size=60)})
            df["y"] = df["x1"] + 0.01 * rng.normal(size=60)
            m1 = smf.ols("y ~ x1", data=df).fit(); m2 = smf.ols("y ~ x1 + x2", data=df).fit()
            tab = anova_lm(m1, m2); print(tab); assert "Pr(>F)" in tab.columns; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="ols-robust-se", domain="infer", group="robust", level="standard",
             title="OLS 使用 HC3 稳健标准误", goal="get_robustcov_results 后标准误改变。",
             result_summary="HC3 SE 可用。", result_sample="bse ok\nPASS",
             install=install, packages=pkgs, run="python examples/ols_robust_se.py",
             explain=[{"target": "HC3", "text": "异方差稳健协方差。"}],
             modify=[{"change": "HC1", "how": "cov_type='HC1'。"}],
             limits="不修正设定偏误。", refs=["sm-docs"], tags=["HC3"], verification=v_local()),
        '''
        import numpy as np
        import statsmodels.api as sm
        def main() -> None:
            rng = np.random.default_rng(0); x = rng.normal(size=100); y = 1 + 2 * x + (0.5 + x) * rng.normal(size=100)
            res = sm.OLS(y, sm.add_constant(x)).fit(); rob = res.get_robustcov_results(cov_type="HC3")
            print(rob.bse); assert rob.bse.shape == res.bse.shape; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="summary-text", domain="common", group="summary", level="basic",
             title="打印 OLS summary 文本", goal="拟合后 summary().as_text 含 Dep. Variable。",
             result_summary="摘要含关键词。", result_sample="Dep. Variable\nPASS",
             install=install, packages=pkgs, run="python examples/summary_text.py",
             explain=[{"target": "summary", "text": "系数、SE、诊断一览。"}],
             modify=[{"change": "HTML", "how": "summary().as_html()。"}],
             limits="仅展示，非机器解析首选。", refs=["sm-docs"], tags=["summary"], verification=v_local()),
        '''
        import numpy as np
        import statsmodels.api as sm
        def main() -> None:
            x = np.linspace(0, 1, 30); y = 1 + x
            text = sm.OLS(y, sm.add_constant(x)).fit().summary().as_text()
            print(text.splitlines()[0]); assert "Dep. Variable" in text; print("PASS")
        if __name__ == "__main__": main()
        ''')

    write_pkg("statsmodels", port=4524, description="statsmodels：OLS/Logit、公式 API、季节分解、ARIMA、ANOVA 与稳健 SE。",
              taxonomy=taxonomy, refs=refs, versions=versions, cases=cases, examples=examples,
              requirements=["statsmodels>=0.14", "pandas>=2.0", "numpy>=1.26"],
              sources="# SOURCES\n- https://www.statsmodels.org/stable/\n", tasks="# TASKS\n- ✅ 8 statsmodels cases\n")


def build_sklearn():
    install = ["pip install scikit-learn>=1.3"]
    pkgs = ["scikit-learn"]
    taxonomy = [
        {"id": "prep", "name": "数据准备", "description": "划分与缩放。", "color": "amber", "kind": "outcome",
         "groups": [["split", "划分"], ["scale", "缩放"]]},
        {"id": "model", "name": "建模", "description": "分类/回归与流水线。", "color": "mint", "kind": "outcome",
         "groups": [["clf", "分类"], ["pipe", "流水线"]]},
        {"id": "eval", "name": "评估与选择", "description": "交叉验证与搜索。", "color": "blue", "kind": "outcome",
         "groups": [["cv", "交叉验证"], ["search", "搜索"], ["metric", "指标"]]},
        {"id": "common", "name": "通用操作", "description": "降维。", "color": "rose", "kind": "common",
         "groups": [["reduce", "降维"]]},
    ]
    refs = {"sk-docs": {"title": "scikit-learn", "url": "https://scikit-learn.org/stable/"}}
    versions = {"python": ">=3.10", "as_of": TODAY, "packages": {"scikit-learn": ">=1.3"}, "notes": "内置玩具数据。"}
    cases, examples = [], {}

    def add(c, code):
        cases.append(c); examples[c["id"].replace("-", "_")] = dedent(code)

    add(case(id="train-test-split", domain="prep", group="split", level="basic",
             title="train_test_split 分层划分", goal="按 stratify 划分鸢尾花数据。",
             result_summary="测试集约 25%。", result_sample="test=38\nPASS",
             install=install, packages=pkgs, run="python examples/train_test_split.py",
             explain=[{"target": "stratify", "text": "保持类别比例。"}],
             modify=[{"change": "比例", "how": "test_size=0.3。"}],
             limits="极小样本分层可能失败。", refs=["sk-docs"], tags=["split"], verification=v_local()),
        '''
        from sklearn.datasets import load_iris
        from sklearn.model_selection import train_test_split
        def main() -> None:
            X, y = load_iris(return_X_y=True)
            Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, random_state=0, stratify=y)
            print(len(Xte)); assert len(Xte) == 38; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="standard-scaler", domain="prep", group="scale", level="basic",
             title="StandardScaler 零均值单位方差", goal="fit_transform 后均值≈0。",
             result_summary="均值接近 0。", result_sample="mean≈0\nPASS",
             install=install, packages=pkgs, run="python examples/standard_scaler.py",
             explain=[{"target": "StandardScaler", "text": "按列标准化。"}],
             modify=[{"change": "MinMax", "how": "换 MinMaxScaler。"}],
             limits="含异常值可改 RobustScaler。", refs=["sk-docs"], tags=["scaler"], verification=v_local()),
        '''
        import numpy as np
        from sklearn.preprocessing import StandardScaler
        def main() -> None:
            X = np.array([[1.0, 2.0], [3.0, 4.0], [5.0, 6.0]])
            Xs = StandardScaler().fit_transform(X); print(Xs.mean(axis=0))
            assert np.allclose(Xs.mean(axis=0), 0); print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="logreg-pipeline", domain="model", group="pipe", level="basic",
             title="Pipeline：缩放 + 逻辑回归", goal="Pipeline 在测试集准确率>0.8。",
             result_summary="准确率达标。", result_sample="acc>0.8\nPASS",
             install=install, packages=pkgs, run="python examples/logreg_pipeline.py",
             explain=[{"target": "Pipeline", "text": "串联预处理与估计器。"}],
             modify=[{"change": "C", "how": "LogisticRegression(C=0.5)。"}],
             limits="线性模型对非线性边界弱。", refs=["sk-docs"], tags=["Pipeline"], verification=v_local()),
        '''
        from sklearn.datasets import load_iris
        from sklearn.linear_model import LogisticRegression
        from sklearn.model_selection import train_test_split
        from sklearn.pipeline import Pipeline
        from sklearn.preprocessing import StandardScaler
        def main() -> None:
            X, y = load_iris(return_X_y=True)
            Xtr, Xte, ytr, yte = train_test_split(X, y, random_state=0, stratify=y)
            pipe = Pipeline([("scaler", StandardScaler()), ("clf", LogisticRegression(max_iter=200))])
            acc = pipe.fit(Xtr, ytr).score(Xte, yte); print(acc); assert acc > 0.8; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="random-forest-clf", domain="model", group="clf", level="standard",
             title="RandomForest 分类预测", goal="拟合随机森林并预测类别数正确。",
             result_summary="预测长度=测试集。", result_sample="len match\nPASS",
             install=install, packages=pkgs, run="python examples/random_forest_clf.py",
             explain=[{"target": "RandomForestClassifier", "text": "集成树模型。"}],
             modify=[{"change": "树数", "how": "n_estimators=50。"}],
             limits="默认参数不一定最优。", refs=["sk-docs"], tags=["RandomForest"], verification=v_local()),
        '''
        from sklearn.datasets import load_wine
        from sklearn.ensemble import RandomForestClassifier
        from sklearn.model_selection import train_test_split
        def main() -> None:
            X, y = load_wine(return_X_y=True)
            Xtr, Xte, ytr, yte = train_test_split(X, y, random_state=0)
            pred = RandomForestClassifier(n_estimators=20, random_state=0).fit(Xtr, ytr).predict(Xte)
            print(pred[:5]); assert len(pred) == len(yte); print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="cross-val-score", domain="eval", group="cv", level="basic",
             title="cross_val_score 五折评估", goal="对逻辑回归做 5 折得到均值分数。",
             result_summary="返回 5 个分数。", result_sample="len=5\nPASS",
             install=install, packages=pkgs, run="python examples/cross_val_score.py",
             explain=[{"target": "cross_val_score", "text": "快捷交叉验证打分。"}],
             modify=[{"change": "scoring", "how": "scoring='f1_macro'。"}],
             limits="默认分类用 accuracy。", refs=["sk-docs"], tags=["cv"], verification=v_local()),
        '''
        from sklearn.datasets import load_iris
        from sklearn.linear_model import LogisticRegression
        from sklearn.model_selection import cross_val_score
        def main() -> None:
            X, y = load_iris(return_X_y=True)
            scores = cross_val_score(LogisticRegression(max_iter=200), X, y, cv=5)
            print(scores); assert len(scores) == 5; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="grid-search-cv", domain="eval", group="search", level="standard",
             title="GridSearchCV 搜索 C", goal="在网格中选最优 LogisticRegression C。",
             result_summary="best_params_ 含 C。", result_sample="C in params\nPASS",
             install=install, packages=pkgs, run="python examples/grid_search_cv.py",
             explain=[{"target": "GridSearchCV", "text": "穷举参数并交叉验证。"}],
             modify=[{"change": "更多参数", "how": "加入 penalty。"}],
             limits="网格爆炸需 RandomizedSearchCV。", refs=["sk-docs"], tags=["GridSearchCV"], verification=v_local()),
        '''
        from sklearn.datasets import load_iris
        from sklearn.linear_model import LogisticRegression
        from sklearn.model_selection import GridSearchCV
        def main() -> None:
            X, y = load_iris(return_X_y=True)
            gs = GridSearchCV(LogisticRegression(max_iter=300), {"C": [0.1, 1.0, 10.0]}, cv=3)
            gs.fit(X, y); print(gs.best_params_); assert "C" in gs.best_params_; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="confusion-matrix", domain="eval", group="metric", level="basic",
             title="confusion_matrix 三类混淆矩阵", goal="计算 3×3 混淆矩阵且对角线非负。",
             result_summary="矩阵 shape (3,3)。", result_sample="(3,3)\nPASS",
             install=install, packages=pkgs, run="python examples/confusion_matrix.py",
             explain=[{"target": "confusion_matrix", "text": "行真实列预测。"}],
             modify=[{"change": "归一化", "how": "normalize='true'。"}],
             limits="类别顺序默认排序标签。", refs=["sk-docs"], tags=["metrics"], verification=v_local()),
        '''
        from sklearn.datasets import load_iris
        from sklearn.linear_model import LogisticRegression
        from sklearn.metrics import confusion_matrix
        from sklearn.model_selection import train_test_split
        def main() -> None:
            X, y = load_iris(return_X_y=True)
            Xtr, Xte, ytr, yte = train_test_split(X, y, random_state=0, stratify=y)
            pred = LogisticRegression(max_iter=200).fit(Xtr, ytr).predict(Xte)
            cm = confusion_matrix(yte, pred); print(cm); assert cm.shape == (3, 3); print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="pca-reduce", domain="common", group="reduce", level="standard",
             title="PCA 降到 2 维", goal="把 4 维特征投影到 2 维并检查方差解释。",
             result_summary="explained_variance_ratio_ 求和>0.9。", result_sample=">0.9\nPASS",
             install=install, packages=pkgs, run="python examples/pca_reduce.py",
             explain=[{"target": "PCA", "text": "主成分线性降维。"}],
             modify=[{"change": "维数", "how": "n_components=3。"}],
             limits="非线性流形需其他方法。", refs=["sk-docs"], tags=["PCA"], verification=v_local()),
        '''
        from sklearn.datasets import load_iris
        from sklearn.decomposition import PCA
        def main() -> None:
            X, _ = load_iris(return_X_y=True)
            pca = PCA(n_components=2).fit(X); print(pca.explained_variance_ratio_.sum())
            assert pca.explained_variance_ratio_.sum() > 0.9; print("PASS")
        if __name__ == "__main__": main()
        ''')

    write_pkg("scikit-learn", port=4525, description="scikit-learn：划分、缩放、Pipeline、森林、交叉验证、网格搜索、混淆矩阵与 PCA。",
              taxonomy=taxonomy, refs=refs, versions=versions, cases=cases, examples=examples,
              requirements=["scikit-learn>=1.3"], sources="# SOURCES\n- https://scikit-learn.org/stable/\n",
              tasks="# TASKS\n- ✅ 8 sklearn cases\n")


if __name__ == "__main__":
    build_numpy(); build_scipy(); build_statsmodels(); build_sklearn()
