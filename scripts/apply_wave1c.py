#!/usr/bin/env python3
"""Apply Batch 1 Wave 1C (numpy, matplotlib, duckdb, sqlalchemy, scikit-learn) plain-language + P2 depth upgrades."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path("/Volumes/个人资料/2026/开发项目/一次性应用/Gallery_Taxonomy")

UPDATES = {
    "data-engineering/numpy": {
        "taxonomy": [
            {
                "id": "array",
                "name": "创建数组、调整形状与拼接",
                "description": "把普通 Python 列表变成高性能数值数组，指定精度，并像积木一样改变行列形状或拼接矩阵。",
                "color": "amber",
                "kind": "outcome",
                "groups": [["create", "创建与指定精度"], ["shape", "变形与拼接"]]
            },
            {
                "id": "ops",
                "name": "整表批量运算、条件筛选与限幅",
                "description": "不用写慢吞吞的 for 循环，一次性对整张矩阵做加减、按条件挑数和上下限截断。",
                "color": "mint",
                "kind": "outcome",
                "groups": [["broadcast", "自动对齐运算（广播）"], ["index", "按条件筛选元素"], ["ufunc", "限幅与条件替换"]]
            },
            {
                "id": "linalg",
                "name": "解线性方程组与可复现随机数",
                "description": "直接求解联立方程组，并用新版随机数生成器产出每次重跑都一模一样的抽样结果。",
                "color": "blue",
                "kind": "outcome",
                "groups": [["solve", "解方程组"], ["random", "可复现随机抽样"]]
            },
            {
                "id": "common",
                "name": "数组高速存盘与读回",
                "description": "把算好的大数组直接存成 `.npy` 二进制文件，下次毫秒级原样读回。",
                "color": "rose",
                "kind": "common",
                "groups": [["io", "二进制存取（.npy）"]]
            }
        ],
        "cases": {
            "array-create-dtype": {
                "title": "把列表建成指定精度的 NumPy 数值数组，省内存又能高速计算",
                "goal": "Python 原生列表里可以混装各种类型，算几百万个数字时又慢又占内存。本案例用 `np.array(..., dtype=np.float64)` 创建统一精度的数值向量，并核对底层存储类型，为所有科学计算打好地基。",
                "result_summary": "成功创建双精度浮点数组，核对 `dtype` 为 `float64`。",
                "explain": [
                    {"target": "np.array([...], dtype=np.float64)", "text": "把普通列表转成一块连续内存里的同类型数组，所有元素整齐排列，底层由 C 语言加速运算。"},
                    {"target": "dtype 数据精度控制", "text": "决定每个数字占多少字节：`float64`（双精度小数）计算最稳，`float32` 省一半内存常用于深度学习，`int32` 适合纯整数计数。"},
                    {"target": "arr.dtype 核对习惯", "text": "建完数组后检查 `dtype`，能避免整数列不小心变成小数，或低精度整数发生意外截断。"}
                ],
                "modify": [
                    {"change": "改成只存整数以节省一半内存", "how": "把 `dtype=np.float64` 换成 `dtype=np.int32` 或 `dtype=np.int64`。"},
                    {"change": "把已有数组安全转换到新精度", "how": "调用 `arr.astype(np.float32)` 生成一份新类型的副本，适合喂给 GPU 模型。"}
                ],
                "limits": "整数类型（如 `int8`、`uint8`）超出范围时会静默回绕溢出而不会报错，做大数累加前需先升级到 `int64` 或 `float64`。"
            },
            "broadcast-add": {
                "title": "矩阵每一行同时加上一个偏移向量：用“广播”省掉嵌套循环",
                "goal": "给一张 3×3 表格的每一行都加上同一组基准偏移量 `[1, 2, 3]`，传统写法要套两层 `for` 循环。NumPy 的“广播（Broadcasting）”机制能自动把短向量沿行对齐补全，一行加法瞬间算完。",
                "result_summary": "形状为 `(3, 3)` 的矩阵与 `(3,)` 行向量自动按列对齐相加，第一行变为 `[1, 2, 3]`。",
                "explain": [
                    {"target": "广播机制（Broadcasting）", "text": "当两个数组维度不一样但尾端长度匹配（如 `(3, 3)` 和 `(3,)`）时，NumPy 会在逻辑上自动把行向量“铺满每一行”再逐元素相加。"},
                    {"target": "零拷贝高效执行", "text": "广播并不会真的在内存里把小向量复制 3 份，而是用步长技巧直接计算，既快又省内存。"},
                    {"target": "特征归一化与偏置相加的基础", "text": "机器学习里“每列减去该列均值”或神经网络里“矩阵加上偏置项 `bias`”，全靠广播一行搞定。"}
                ],
                "modify": [
                    {"change": "改成给每一列加上不同的列偏移", "how": "把一维向量变形为列向量 `col = np.array([10, 20, 30]).reshape(3, 1)`，再执行 `mat + col`。"},
                    {"change": "把加法换成整行缩放（乘法）", "how": "直接写 `mat * weights`，每一列就会按对应权重等比缩放。"}
                ],
                "limits": "如果两个数组从右往左对齐时出现既不相等也不为 1 的维度（例如 `(3, 3)` 加 `(2,)`），NumPy 会立刻抛出 `ValueError` 拒绝计算。"
            },
            "fancy-index-mask": {
                "title": "用布尔条件一次筛出数组里所有正数，告别手写循环过滤",
                "goal": "从一长串温度、收益或误差数字里挑出“大于 0”的元素，用 NumPy 的布尔掩码（Boolean Mask）只需一行 `a[a > 0]`，既清晰又比 Python 列表推导快几十倍。",
                "result_summary": "精准筛出所有大于 0 的元素，得到新数组 `[1, 3]`。",
                "explain": [
                    {"target": "a > 0 生成布尔掩码", "text": "对整个数组做比较不会得到单个 True/False，而是得到一条等长的真假清单（如 `[False, True, False, True]`）。"},
                    {"target": "a[mask] 按真假清单提取", "text": "把布尔数组放进方括号里索引，NumPy 只挑出对应位置为 `True` 的元素组成结果数组。"},
                    {"target": "支持多条件组合", "text": "用 `&`（且）、`|`（或）、`~`（非）搭配括号，可以轻松写出 `(a > 0) & (a < 10)` 这类复合筛选。"}
                ],
                "modify": [
                    {"change": "把数组里所有负数直接归零（就地替换）", "how": "写成 `a[a < 0] = 0`，不用新建变量就能原地把负数全改掉。"},
                    {"change": "统计大于 0 的元素一共有几个", "how": "直接算 `int((a > 0).sum())`（在 Python 里 `True` 当 1、`False` 当 0）。"}
                ],
                "limits": "布尔掩码索引返回的是数据的新拷贝（copy）而非视图，修改返回的新数组不会影响原数组；写多条件时必须用 `&`/`|` 并给每个条件加括号，不能用 `and`/`or`。"
            },
            "linalg-solve": {
                "title": "一行代码求解线性方程组 Ax = b，比手算求逆更快更准",
                "goal": "配比优化、电路电流计算、回归拟合里经常遇到形如 $Ax = b$ 的联立线性方程组。本案例用 `np.linalg.solve(A, b)` 直接求出精确未知数向量 `x`，避免先求矩阵逆再相乘带来的数值误差。",
                "result_summary": "成功解出方程组精确解 `x = [1., 2.]`。",
                "explain": [
                    {"target": "np.linalg.solve(A, b)", "text": "底层调用成熟的高性能线性代数库（LAPACK LU 分解）直接解方程，比自己算 `inv(A) @ b` 速度快得多、精度也高得多。"},
                    {"target": "矩阵乘法验证 A @ x", "text": "算完解之后顺手验证 `np.allclose(A @ x, b)`，能立刻确认方程确实解对了。"},
                    {"target": "要求系数矩阵 A 为可逆方阵", "text": "未知数个数和独立方程个数必须一致（即 `A` 是 `n×n` 非奇异方阵）。"}
                ],
                "modify": [
                    {"change": "方程个数多于未知数（超定拟合）时求最优近似解", "how": "改用最小二乘求解：`x, *_ = np.linalg.lstsq(A, b, rcond=None)`。"},
                    {"change": "一次同时解多组不同右端项的方程", "how": "把 `b` 换成二维矩阵（每列是一组右端项），`solve(A, B)` 会一次性算出所有解。"}
                ],
                "limits": "如果系数矩阵 `A` 是奇异矩阵（存在矛盾方程或重复方程，行列式为 0），`linalg.solve` 会抛出 `LinAlgError`，此时应改用 `lstsq` 或检查数据共线性。"
            },
            "random-generator": {
                "title": "用新版随机数生成器做可复现抽样，每次重跑结果一模一样",
                "goal": "做蒙特卡洛模拟、划分训练集或写测试时，如果每次跑出来的随机数都不一样，出了 bug 根本没法复现。本案例用 NumPy 推荐的新版 `default_rng` 搭配固定随机种子，产出完全可复现的正态分布样本。",
                "result_summary": "多次运行均稳定产出完全一致的正态分布随机序列。",
                "explain": [
                    {"target": "np.random.default_rng(seed)", "text": "NumPy 新一代随机数生成器（`Generator`），统计质量更高、速度更快，官方已明确推荐用它取代老旧的全局 `np.random.seed()`。"},
                    {"target": "独立状态不互相干扰", "text": "每个 `rng` 对象自己管自己的随机流，不会像全局随机种子那样因为某个第三方库悄悄抽了几个随机数就把你的序列全打乱。"},
                    {"target": "SeedSequence 固定种子", "text": "只要传入相同的种子编号，在不同时间、不同机器上重跑都能复现同一批实验数据。"}
                ],
                "modify": [
                    {"change": "改成生成 0 到 1 之间的均匀分布随机数", "how": "把 `rng.normal(...)` 换成 `rng.random(size=5)`。"},
                    {"change": "从列表里随机不放回抽样或打乱顺序", "how": "用 `rng.choice(items, size=3, replace=False)` 抽样，或 `rng.shuffle(arr)` 原地洗牌。"}
                ],
                "limits": "老式 `np.random.RandomState` 已处于维护状态不再推荐用于新代码；此外 NumPy 随机数仅适合科学计算，绝不要用于生成密码或安全令牌（安全场景请用标准库 `secrets`）。"
            },
            "reshape-stack": {
                "title": "把一维长条重排成 2×3 表格，再纵向拼成 4×3 大矩阵",
                "goal": "传感器数据或模型特征经常以一条长长的一维数组进来，你需要把它按“每 3 个数一行”折成二维表格，再把两批表格上下拼在一起。本案例演示 `reshape` 变形和 `vstack` 纵向堆叠。",
                "result_summary": "把长度 6 的向量重排为 2×3 矩阵，与另一块 2×3 矩阵纵向堆叠后得到 `4×3` 矩阵。",
                "explain": [
                    {"target": "arr.reshape(2, 3)", "text": "在不改变底层元素顺序的前提下，重新解释数组的“行数和列数”；通常返回零拷贝视图，速度极快。"},
                    {"target": "np.vstack([a, b])", "text": "垂直（Vertical）堆叠：像在表格下面追加新行一样，把列数相同的两块矩阵上下摞起来。"},
                    {"target": "巧用 -1 自动推算维度", "text": "写 `arr.reshape(-1, 3)` 表示“每行固定 3 列，行数你帮我自动算”，处理不确定长度的数据非常好用。"}
                ],
                "modify": [
                    {"change": "把两张行数相同的表左右并排拼在一起", "how": "把 `np.vstack([a, b])` 换成 `np.hstack([a, b])`（水平堆叠）。"},
                    {"change": "把任意多维矩阵拉平成一维长条", "how": "调用 `mat.ravel()`（优先返回视图）或 `mat.flatten()`（返回独立拷贝）。"}
                ],
                "limits": "`reshape` 前后元素总数必须严格相等（例如 6 个数不能变成 2×4）；`vstack` 要求参与堆叠的所有数组列数完全一致，否则报 `ValueError`。"
            },
            "save-load-npy": {
                "title": "把大数组原样存成 .npy 二进制文件，下次毫秒级无损读回",
                "goal": "把几百万个浮点数存成 CSV 不仅体积庞大、读写巨慢，还会损失小数精度和数组形状信息。本案例演示用 NumPy 原生 `.npy` 格式把数组连同形状和精度一起存盘并无损读回校验。",
                "result_summary": "数组成功写入 `.npy` 文件并重新加载，数值、形状与 `dtype` 与原数组完全一致。",
                "explain": [
                    {"target": "np.save(path, arr)", "text": "把数组的形状（shape）、数据类型（dtype）和原始内存字节直接写进 `.npy` 文件，没有文本转换损耗，读写速度极快。"},
                    {"target": "np.load(path)", "text": "直接把 `.npy` 还原成一模一样的 NumPy 数组，不需要重新指定列类型或解析分隔符。"},
                    {"target": "np.array_equal 往返核对", "text": "存完再读回来核对一遍完全相等，是验证中间计算缓存无损的稳妥做法。"}
                ],
                "modify": [
                    {"change": "把多个数组打包存进同一个压缩文件", "how": "改用 `np.savez_compressed('bundle.npz', x=x, y=y)`，读取时用 `data = np.load('bundle.npz'); data['x']`。"},
                    {"change": "只加载超大数组的一小部分不撑爆内存", "how": "读盘时传 `np.load('huge.npy', mmap_mode='r')` 开启内存映射，按需切片读取。"}
                ],
                "limits": "`.npy` 是 NumPy 专属二进制格式，Excel 或普通文本编辑器打不开；若加载来源不明的 `.npy` 文件，务必保持默认 `allow_pickle=False` 防止执行恶意代码。"
            },
            "ufunc-clip-where": {
                "title": "批量把离群数值限制在 [0, 1] 区间，并用 where 做向量化条件替换",
                "goal": "清洗数据时，经常要把超界的异常分数强行压回 `[0, 1]` 合法区间，或者把超过阈值的数字打上标记。本案例用 `np.clip` 一步限幅，再配合 `np.where` 实现整列“如果…就…否则…”的向量化替换。",
                "result_summary": "所有超界数值被精准截断在 `[0, 1]` 内（最大值变为 1），并按条件完成批量标记替换。",
                "explain": [
                    {"target": "np.clip(arr, 0, 1)", "text": "相当于给整组数字装上地板和天花板：小于 0 的全抬到 0，大于 1 的全压到 1，中间的保持不动。"},
                    {"target": "np.where(cond, a, b)", "text": "向量化版本的 `if/else`：对数组里每个位置逐一判断，满足 `cond` 就取 `a`，不满足就取 `b`，一行处理百万数据。"},
                    {"target": "通用函数（ufunc）加速", "text": "这类按元素并行计算的内置函数全部在底层 C 循环里跑完，比 Python 手写 `if` 循环快上百倍。"}
                ],
                "modify": [
                    {"change": "直接原地修改原数组不额外占内存", "how": "在 `np.clip(arr, 0, 1, out=arr)` 里传入 `out=arr` 就地写入。"},
                    {"change": "只找满足条件的下标位置", "how": "只传一个参数 `np.where(arr > 0.5)`，会返回所有达标元素的坐标索引。"}
                ],
                "limits": "`np.where(cond, a, b)` 会把 `a` 和 `b` 两个分支都先算出来再按条件挑选；如果某个分支含除零等危险运算（如 `1 / x`），应先做好保护避免警告或产生 `inf`。"
            }
        }
    },
    "data-engineering/matplotlib": {
        "taxonomy": [
            {
                "id": "basic",
                "name": "最常用的四种基础统计图",
                "description": "用几行代码画出折线图、散点图、柱状图和分布直方图，并高清导出为图片。",
                "color": "amber",
                "kind": "outcome",
                "groups": [["line", "趋势折线图"], ["scatter", "分类散点图"], ["bar", "类别柱状图"], ["hist", "分布直方图"]]
            },
            {
                "id": "layout",
                "name": "多图组合排版与双纵轴对比",
                "description": "在一张画布上拼出上下对齐的子图，或在同一张图里用左右双纵轴对比不同量纲指标。",
                "color": "mint",
                "kind": "outcome",
                "groups": [["subplot", "多子图拼版"], ["twin", "左右双 Y 轴"]]
            },
            {
                "id": "annotate",
                "name": "标出关键峰值与绘制矩阵热力图",
                "description": "给图表里的最高点加上带箭头的文字批注，或把二维数字矩阵可视化成带色阶的热力图。",
                "color": "blue",
                "kind": "outcome",
                "groups": [["text", "峰值箭头标注"], ["image", "矩阵热力图"]]
            },
            {
                "id": "common",
                "name": "高清导出与无屏环境保存",
                "description": "在服务器或脚本里静默渲染并导出 PNG/SVG 图片文件。",
                "color": "rose",
                "kind": "common",
                "groups": [["save", "导出图片文件"]]
            }
        ],
        "cases": {
            "annotate-point": {
                "title": "给折线图最高点加上带箭头的文字标注，让读者一眼看到重点",
                "goal": "光把曲线画出来还不够，汇报图表往往需要用箭头直接指着“最高峰值”或“上线节点”写上说明。本案例找出数据最大值坐标，用 `ax.annotate` 画出指向峰值的箭头与批注并保存为 PNG。",
                "result_summary": "成功导出带有峰值箭头与文字说明的 PNG 图表文件。",
                "explain": [
                    {"target": "ax.annotate(text, xy=..., xytext=...)", "text": "`xy` 是箭头尖端指着的数据点坐标，`xytext` 是文字标签摆放的位置，两者错开一点文字就不会压住曲线。"},
                    {"target": "arrowprops 箭头样式", "text": "通过字典控制箭头形状、粗细和颜色（例如 `{'arrowstyle': '->'}`），让标注清晰又不抢画面风头。"},
                    {"target": "面向对象写法（fig, ax）", "text": "用 `fig, ax = plt.subplots()` 显式拿到画布和坐标系，比隐式的全局 `plt.xxx` 更适合精细排版与多图管理。"}
                ],
                "modify": [
                    {"change": "把文字挪到箭头左上角防止超出画布", "how": "调整 `xytext` 坐标，或改用相对偏移 `textcoords='offset points', xytext=(-40, 15)`。"},
                    {"change": "给批注文字加上浅色圆角底框", "how": "传入 `bbox={'boxstyle': 'round,pad=0.3', 'facecolor': '#fff7ed', 'edgecolor': '#fb923c'}`。"}
                ],
                "limits": "默认坐标系下 `xytext` 写死数据值在换一批数据时容易跑出画框，动态报表建议用 `textcoords='offset points'` 按像素偏移摆放文字。"
            },
            "bar-chart": {
                "title": "画一张柱状图直观对比三类商品的销量高低",
                "goal": "想比较几个离散分类（比如不同门店、不同品类）的数值大小，柱状图是最直观的选择。本案例把三类销量画成柱状图并保存为高清 PNG。",
                "result_summary": "成功生成三类商品销量对比的柱状图 PNG 文件。",
                "explain": [
                    {"target": "ax.bar(categories, values)", "text": "横轴传入分类名列表，纵轴传入对应高度数值，Matplotlib 会自动等距排布每根柱子。"},
                    {"target": "标题与坐标轴标签", "text": "配合 `ax.set_title()` 和 `ax.set_ylabel()` 写清图表主题和单位，避免读者看不懂柱子代表什么。"},
                    {"target": "fig.savefig(...) 静默导出", "text": "无需弹出桌面窗口就能把图表直接保存成图片，适合放进自动化日报脚本。"}
                ],
                "modify": [
                    {"change": "分类名字太长时改成横向条形图", "how": "把 `ax.bar(...)` 换成 `ax.barh(...)`，长中文名称横着排更好读。"},
                    {"change": "在每根柱子顶部直接标出具体数字", "how": "接一句 `bars = ax.bar(...); ax.bar_label(bars)`，读者不用对着纵轴猜高度。"}
                ],
                "limits": "当类别超过十几个时，横轴文字容易互相重叠，需要旋转刻度（`tick_params(axis='x', rotation=45)`）或改用横向条形图。"
            },
            "hist-bins": {
                "title": "画分布直方图（Histogram）：一眼看清数据集中在哪、有没有长尾",
                "goal": "拿到几百个用户分数、响应耗时或测量值时，光看平均值很容易被极端值骗了。本案例把正态随机样本切分成指定数量的分箱（`bins`）画出直方图，直观呈现数据分布形状。",
                "result_summary": "成功生成正态分布样本的频数直方图 PNG。",
                "explain": [
                    {"target": "ax.hist(data, bins=...)", "text": "自动把数值范围切成若干等宽区间（箱子），数出落进每个区间的数据个数并画成紧挨着的柱子。"},
                    {"target": "bins 分箱数的选择", "text": "`bins` 太少会掩盖细节（像一坨砖头），太多又会噪点满天飞；日常可先试 `bins='auto'` 或 15–30。"},
                    {"target": "柱状图 vs 直方图", "text": "柱状图比的是“不同类别谁高谁低”，直方图看的是“连续数值的疏密分布”，两者用途完全不同。"}
                ],
                "modify": [
                    {"change": "把纵轴从“个数”改成“概率密度”（方便和理论曲线叠加）", "how": "加上参数 `ax.hist(data, bins=20, density=True, alpha=0.7)`。"},
                    {"change": "给柱子加白色描边让分界更清晰", "how": "传入 `edgecolor='white'`，相邻区间一目了然。"}
                ],
                "limits": "直方图的视觉形状对 `bins` 数量和区间起点非常敏感，探索重要分布时建议换两组 `bins` 或配合箱线图/核密度图一起看。"
            },
            "imshow-heatmap": {
                "title": "把二维数字矩阵画成带色阶条的热力图，一眼找出高低分布",
                "goal": "相关性矩阵、混淆矩阵或网格温度场直接看一堆数字眼花缭乱。本案例用 `ax.imshow` 把二维数组映射成不同深浅的颜色格子，并配上一根色阶标尺（`colorbar`），高低数值一眼辨明。",
                "result_summary": "成功生成带颜色标尺（`colorbar`）的二维矩阵热力图 PNG。",
                "explain": [
                    {"target": "ax.imshow(matrix)", "text": "把二维数组的每个元素当成一个像素格，按数值大小查配色表上色，瞬间把数字表变成热力图。"},
                    {"target": "fig.colorbar(im, ax=ax)", "text": "在图侧挂一根颜色标尺，告诉读者“亮黄代表多少、深紫代表多少”，没有色阶的热力图是没法读数的。"},
                    {"target": "配色方案（cmap）", "text": "默认或 `viridis` 这类感知均匀配色对色弱友好，且黑白打印后依然能分清深浅。"}
                ],
                "modify": [
                    {"change": "切换配色方案（如冷暖双色看正负相关）", "how": "传入 `ax.imshow(matrix, cmap='coolwarm', vmin=-1, vmax=1)`，让 0 落在白色中间。"},
                    {"change": "把每个格子的具体数值也印在格子中央", "how": "用两层小循环调用 `ax.text(j, i, f'{matrix[i,j]:.2f}', ha='center', va='center')`。"}
                ],
                "limits": "`imshow` 默认把第 0 行画在最上方（图像坐标习惯）；如果你画的是数学坐标系（y 轴向上增大），需显式传 `origin='lower'`。"
            },
            "line-plot-savefig": {
                "title": "画一条最简趋势折线图，并无弹窗高清保存成 PNG 图片",
                "goal": "这是用 Matplotlib 生成静态报告图表的最小完整闭环：算出 $y = x^2$ 曲线数据，画成折线图并调用 `savefig` 导出成 PNG 文件，全程无需图形界面也能在服务器里稳稳运行。",
                "result_summary": "成功绘制 $y = x^2$ 曲线并导出为本地 PNG 图片文件。",
                "explain": [
                    {"target": "ax.plot(x, y)", "text": "Matplotlib 最基础的二维连线方法，把对应的 `(x, y)` 坐标点按顺序连成折线。"},
                    {"target": "fig.savefig(path, dpi=150)", "text": "把整张画布渲染导出为 PNG（或 PDF/SVG 矢量图）；调高 `dpi` 可让插进 PPT 或论文的图表更清晰。"},
                    {"target": "plt.close(fig) 释放内存", "text": "批量循环生成几十张图时，每保存完一张顺手 `plt.close(fig)`，避免画布对象堆积把内存撑爆。"}
                ],
                "modify": [
                    {"change": "把实线改成虚线并在数据点上加圆点标记", "how": "写成 `ax.plot(x, y, linestyle='--', marker='o', linewidth=2)`。"},
                    {"change": "导出放大绝不模糊的矢量图", "how": "把保存文件名后缀从 `.png` 改成 `.svg` 或 `.pdf`，Matplotlib 会自动按矢量格式输出。"}
                ],
                "limits": "在无桌面环境的 Linux 服务器或后台定时任务中，导入 `pyplot` 前需设置非交互后端 `matplotlib.use('Agg')`，否则可能因找不到显示器而报错。"
            },
            "scatter-colors": {
                "title": "画分类散点图：用不同颜色区分两组数据点的聚集规律",
                "goal": "想观察两个变量之间有没有相关性，或者两组样本在平面上能不能分开，散点图是首选。本案例把两组数据点涂上不同颜色画在同一坐标系里并导出 PNG。",
                "result_summary": "成功保存包含两组不同颜色点群的散点图 PNG。",
                "explain": [
                    {"target": "ax.scatter(x, y, c=...)", "text": "在 `(x, y)` 位置画出独立离散点；参数 `c` 可以传颜色名或数值数组，实现按类别或按大小着色。"},
                    {"target": "label + ax.legend() 图例", "text": "给每组散点加上 `label` 并调用 `ax.legend()`，读者才能知道蓝点和橙点分别代表哪一组。"},
                    {"target": "透明度防重叠（alpha）", "text": "点比较多时加上 `alpha=0.7`，重叠密集区域会自动变深，一眼看出数据扎堆的地方。"}
                ],
                "modify": [
                    {"change": "把每个点的大小也绑定到第三个指标（气泡图）", "how": "传入 `s=sizes`（例如 `s=50` 或传入与点数等长的面积数组）。"},
                    {"change": "给不同组换不同点形状（圆点/三角）", "how": "在两组 `scatter` 里分别指定 `marker='o'` 和 `marker='^'`，黑白打印也能分清。"}
                ],
                "limits": "当散点数量超过几万个时，导出 PDF/SVG 矢量图会变得极大且打开卡顿，可加 `rasterized=True` 把散点层光栅化而保持坐标轴文字清晰。"
            },
            "subplots-grid": {
                "title": "用 subplots 拼出上下对齐的双子图，共享同一条横轴方便对照",
                "goal": "同时看“销售额曲线”和“广告投入曲线”时，如果分成两张独立图片，很难对齐同一天发生了什么。本案例用 `plt.subplots(2, 1, sharex=True)` 画出上下紧贴、横轴完全对齐的双子图。",
                "result_summary": "成功导出上下排列且共享横轴刻度与标签的双子图 PNG。",
                "explain": [
                    {"target": "fig, axes = plt.subplots(2, 1, sharex=True)", "text": "一次在画布上划出 2 行 1 列两个子坐标系；`sharex=True` 让上下两图严格对齐横轴并省去上面重复的横轴刻度。"},
                    {"target": "分别操作 axes[0] 和 axes[1]", "text": "每个子图都是独立的 `Axes` 对象，可以各自画不同曲线、设各自纵轴标题，互不干扰。"},
                    {"target": "自动紧凑排版防文字遮挡", "text": "配合 `constrained_layout=True` 或 `fig.tight_layout()`，自动留出合理间距防止标题和刻度撞在一起。"}
                ],
                "modify": [
                    {"change": "改成 2×2 四宫格仪表盘", "how": "写成 `fig, axes = plt.subplots(2, 2, figsize=(10, 8))`，然后用 `axes[0, 0]` 到 `axes[1, 1]` 分别作图。"},
                    {"change": "给整张大图加一个居中总标题", "how": "调用 `fig.suptitle('月度核心指标对照', fontsize=14)`。"}
                ],
                "limits": "子图很多时若不调大 `figsize` 或不开启 `constrained_layout=True`，各子图坐标轴文字很容易互相挤压重叠。"
            },
            "twinx-dual-axis": {
                "title": "在同一张图里加左右双 Y 轴，同时对比“销量”和“单价”走势",
                "goal": "销量是几千件、单价是几十元，如果硬画在同一个纵轴上，单价曲线会被压成贴着地板的一条直线。本案例用 `ax.twinx()` 在右侧挂出第二条纵轴，让两个量纲悬殊的指标在同一时间轴上清晰对照。",
                "result_summary": "成功生成左轴显示销量、右轴显示价格的双纵轴对比 PNG。",
                "explain": [
                    {"target": "ax2 = ax1.twinx()", "text": "创建一个和 `ax1` 完全共享横轴、但拥有独立右侧纵轴的新坐标系，专门用来叠画第二种量纲的数据。"},
                    {"target": "左右颜色呼应", "text": "把左轴曲线与左轴标题涂成同一种颜色、右轴曲线与右轴标题涂成另一种颜色，读者才不会看串轴。"},
                    {"target": "合并双轴图例", "text": "分别画在 `ax1` 和 `ax2` 上的曲线默认图例是分开的，必要时可把两边的 `handles, labels` 拼在一起统一显示。"}
                ],
                "modify": [
                    {"change": "让左右轴标题和刻度颜色与对应曲线一致", "how": "调用 `ax1.set_ylabel('销量', color='tab:blue')` 和 `ax2.set_ylabel('价格', color='tab:red')`。"},
                    {"change": "左轴画柱状图、右轴叠增长率折线", "how": "在 `ax1` 上画 `ax1.bar(...)`，在 `ax2` 上画 `ax2.plot(...)`，这是商业汇报里最经典的组合图。"}
                ],
                "limits": "双 Y 轴因为左右刻度比例可以任意拉伸，容易让读者误解两条线的交叉点或涨跌幅度；面向严谨分析时，上下分图（`subplots`）往往比双轴更不易误导。"
            }
        }
    },
    "data-engineering/duckdb": {
        "taxonomy": [
            {
                "id": "sql",
                "name": "免部署直接跑高性能 SQL 分析",
                "description": "不用装 MySQL 或 Postgres 服务器，在 Python 进程里直接跑聚合、联表和累计窗口函数。",
                "color": "amber",
                "kind": "outcome",
                "groups": [["basic", "基础查询与汇总"], ["analytics", "联表与窗口分析"]]
            },
            {
                "id": "io",
                "name": "直查 CSV/Parquet 文件与 pandas 表格",
                "description": "不用提前导库，直接拿 SQL 查询本地 CSV、Parquet 大文件，甚至直接查内存里的 pandas DataFrame。",
                "color": "mint",
                "kind": "outcome",
                "groups": [["files", "直查 CSV 与 Parquet"], ["pandas", "用 SQL 查 pandas 表"]]
            },
            {
                "id": "ddl",
                "name": "把查询结果固化成新表",
                "description": "用 CTAS 一句 SQL 把中间分析结果存成新表，方便后续反复查询。",
                "color": "blue",
                "kind": "outcome",
                "groups": [["table", "物化建表（CTAS）"]]
            },
            {
                "id": "common",
                "name": "安全传参防 SQL 注入",
                "description": "用占位符绑定外部查询条件，彻底告别危险的字符串拼接 SQL。",
                "color": "rose",
                "kind": "common",
                "groups": [["params", "参数化查询"]]
            }
        ],
        "cases": {
            "create-table-as": {
                "title": "用 CREATE TABLE AS 把一条复杂查询的结果固化成新表",
                "goal": "做多步数据分析时，如果每次都嵌套三四层子查询，SQL 又长又难读还会重复算。本案例用 `CREATE TABLE ... AS SELECT`（简称 CTAS）把筛选汇总后的结果直接存成一张中间表，再快速统计行数。",
                "result_summary": "成功物化生成包含 2 行数据的新表并通过计数验证。",
                "explain": [
                    {"target": "CREATE TABLE new_tbl AS SELECT ...", "text": "不用先手写一堆列名和类型去建空表，直接把 `SELECT` 查出来的结构和结果一步落成新表。"},
                    {"target": "拆解复杂分析链路", "text": "把“清洗层 → 汇总层 → 指标层”拆成几张清晰的中间表，调试和复查每一步结果轻松很多。"},
                    {"target": "内存库 vs 磁盘库", "text": "默认 `duckdb.connect()` 建的是内存表，脚本跑完自动消失；想要永久保留，连接时传一个 `.duckdb` 文件路径即可。"}
                ],
                "modify": [
                    {"change": "改成只在本会话有效的临时中间表", "how": "把 `CREATE TABLE` 改成 `CREATE TEMP TABLE`，就算连着磁盘库也不会污染正式表清单。"},
                    {"change": "允许重复运行脚本覆盖旧结果", "how": "写成 `CREATE OR REPLACE TABLE ... AS SELECT ...`，重跑不会报“表已存在”。"}
                ],
                "limits": "内存模式下的表随进程结束释放；只有连接本地磁盘文件（如 `duckdb.connect('analytics.duckdb')`）时，建出的表才会真正持久化保存。"
            },
            "groupby-sum": {
                "title": "用 SQL GROUP BY 按商品汇总总销量，一句话出报表",
                "goal": "手里有一张订单流水表，想快速算出每种商品（`sku`）一共卖了多少件，DuckDB 让你在纯 Python 脚本里直接写出标准且极快的 SQL `GROUP BY` 汇总查询。",
                "result_summary": "按 `sku` 分组求和成功，核对商品 `A` 的总销量为 7。",
                "explain": [
                    {"target": "GROUP BY sku", "text": "把所有相同商品编号的记录归成同一组，再对每组内部做求和（`SUM`）、计数（`COUNT`）或求均值（`AVG`）。"},
                    {"target": "列式向量化引擎提速", "text": "DuckDB 底层是专门面向分析的列式数据库，算百万行 `GROUP BY` 通常只要几十毫秒，比传统行式数据库快一个数量级。"},
                    {"target": "直接返回 Python 列表或 DataFrame", "text": "查完调用 `.fetchall()` 拿原生元组列表，或者调用 `.df()` 直接变回 pandas DataFrame 继续画图。"}
                ],
                "modify": [
                    {"change": "只保留总销量达到 5 件以上的热销商品", "how": "在 `GROUP BY sku` 后面追加 `HAVING SUM(qty) >= 5`。"},
                    {"change": "按总销量从高到低排个排行榜", "how": "在末尾追加 `ORDER BY total_qty DESC` 即可。"}
                ],
                "limits": "分组列里如果存在空值（`NULL`），SQL 会把所有 `NULL` 归成单独一组输出；汇总前如需剔除应加 `WHERE sku IS NOT NULL`。"
            },
            "join-two-tables": {
                "title": "用 SQL INNER JOIN 把订单表和商品维表按编号拼在一起",
                "goal": "订单流水里只记了商品编码 `sku`，商品属于哪个品类（`category`）存在另一张商品资料表里。本案例用标准 SQL `INNER JOIN` 将两张表关联，查出每笔订单对应的品类名称。",
                "result_summary": "两张表按 `sku` 精准关联，成功查出商品 `A` 对应的品类为 `food`。",
                "explain": [
                    {"target": "INNER JOIN ... ON o.sku = p.sku", "text": "按两张表共有的编号字段做等值匹配，只保留两边都能对得上号的记录。"},
                    {"target": "表别名（o / p）简化书写", "text": "给长表名起单字母别名，避免两张表都有同名列时产生歧义报错。"},
                    {"target": "支持直接连磁盘文件与内存表", "text": "在 DuckDB 里，你甚至可以把一张内存表直接 `JOIN` 到硬盘上的一个 CSV 或 Parquet 文件上。"}
                ],
                "modify": [
                    {"change": "保留所有订单，即使某些商品还没录进商品表", "how": "把 `INNER JOIN` 改成 `LEFT JOIN`，未匹配的商品品类会显示为 `NULL`。"},
                    {"change": "同时把单价也拼进来顺便算每单金额", "how": "在 `SELECT` 里加上 `o.qty * p.price AS amount`。"}
                ],
                "limits": "用于连接的两个字段数据类型必须兼容（比如都是文本或都是整数）；若右表存在重复主键，关联后订单行数会被意外放大。"
            },
            "pandas-relation": {
                "title": "不导库！直接用 SQL 查询内存里已有的 pandas DataFrame",
                "goal": "很多人写复杂多表关联或窗口统计时，觉得写 SQL 比写一长串 pandas 链式方法爽快得多。DuckDB 可以直接把你内存里的 pandas DataFrame 注册成一张虚拟表，零搬运直接跑 SQL 聚合。",
                "result_summary": "把 DataFrame 注册给 DuckDB 后执行 SQL 汇总，准确算出平均单价 15。",
                "explain": [
                    {"target": "con.register('tbl', df)", "text": "把内存里的 pandas 表格挂上一个 SQL 表名，之后就能像查数据库表一样对它写任意复杂 SQL。"},
                    {"target": "pandas 与 SQL 自由混搭", "text": "清洗和画图用 pandas，复杂分组、多表关联和窗口函数用 DuckDB SQL，各取所长无缝衔接。"},
                    {"target": "零拷贝箭头桥接（Arrow）", "text": "DuckDB 与 pandas/PyArrow 共享列式内存布局，读取百万行 DataFrame 也几乎没有导库等待时间。"}
                ],
                "modify": [
                    {"change": "查完结果直接转回 pandas DataFrame", "how": "在 `con.execute('SELECT ...')` 后面直接接 `.df()` 就能拿回新的 DataFrame。"},
                    {"change": "不显式 register 直接按局部变量名查", "how": "DuckDB 也支持在同作用域下直接 `duckdb.sql('SELECT AVG(price) FROM df')` 扫描当前变量 `df`。"}
                ],
                "limits": "虽然读取很快，但如果把几千万行结果集一次性 `.df()` 拉回 pandas，仍受本机内存与 pandas 对象转换成本限制，建议先在 SQL 里聚合再导出。"
            },
            "param-query": {
                "title": "用 ? 占位符写参数化 SQL，安全传入查询条件杜绝 SQL 注入",
                "goal": "把用户输入直接用 f-string 拼进 SQL（例如 `f\"WHERE sku = '{user_input}'\"`）不仅遇到单引号就会报错，还存在严重的 SQL 注入安全漏洞。本案例用 `?` 占位符把值和 SQL 语句分开传递，既安全又整洁。",
                "result_summary": "通过 `?` 绑定参数成功按 `sku` 精准命中商品 `A`。",
                "explain": [
                    {"target": "WHERE sku = ? 占位符", "text": "SQL 里只留问号坑位，具体查询值作为第二个列表参数传给 `execute(sql, ['A'])`，数据库会自动安全转义。"},
                    {"target": "彻底阻断 SQL 注入", "text": "即便外部传入 `' OR '1'='1` 这种恶意字符串，数据库也只会把它当普通文字去比对，绝不会当成 SQL 指令执行。"},
                    {"target": "自动处理引号与类型", "text": "不用自己操心字符串要不要加单引号、日期怎么格式化，参数绑定全部替你搞定。"}
                ],
                "modify": [
                    {"change": "改成按名字绑定多个参数防填错顺序", "how": "改用命名占位符 `WHERE sku = $sku AND qty >= $min_qty`，第二个参数传字典 `{'sku': 'A', 'min_qty': 2}`。"},
                    {"change": "传入多个参数做区间筛选", "how": "写 `WHERE price BETWEEN ? AND ?`，参数传 `[10, 50]`。"}
                ],
                "limits": "占位符只能用来传“数据值”（如条件值、插入值），不能用来动态替换表名或列名；动态表名/列名必须先经过白名单校验。"
            },
            "parquet-roundtrip": {
                "title": "把表导出成高性能 Parquet 列式文件，再直接用 SQL 读回验证",
                "goal": "相比又大又慢的 CSV，Parquet 是现代数据工程最通用的列式压缩格式——体积常只有 CSV 的五分之一，还自带每列数据类型。本案例用 `COPY ... TO` 导出 Parquet 文件，再直接拿 SQL 读回统计行数。",
                "result_summary": "成功将数据导出为 `.parquet` 文件并重新用 SQL 读回，确认保留全部 2 行记录。",
                "explain": [
                    {"target": "COPY tbl TO '...parquet' (FORMAT PARQUET)", "text": "DuckDB 原生高速导出语句，一条 SQL 就能把整张表或任意查询结果压成标准 Parquet 文件。"},
                    {"target": "SELECT * FROM 'file.parquet' 直查文件", "text": "DuckDB 甚至不需要建表导入，直接把文件路径写在 `FROM` 后面就能像查数据库一样筛选和汇总。"},
                    {"target": "按列裁剪只读需要的列", "text": "遇到几十列的宽表 Parquet 时，如果你只 `SELECT sku, qty`，DuckDB 压根不会去读硬盘上其他列，速度快到飞起。"}
                ],
                "modify": [
                    {"change": "开启更高压缩比节省硬盘空间", "how": "在导出选项里加上 `(FORMAT PARQUET, COMPRESSION 'ZSTD')`。"},
                    {"change": "一次性把整个文件夹下几十个 Parquet 合并查", "how": "直接写 `SELECT COUNT(*) FROM 'data/2026-*.parquet'`，通配符自动合并所有分片。"}
                ],
                "limits": "导出目标目录必须已存在且具备写入权限；如果磁盘上已有同名文件，`COPY TO` 默认会直接覆盖。"
            },
            "read-csv-auto": {
                "title": "用 read_csv_auto 自动识别表头和类型，直接拿 SQL 查本地 CSV",
                "goal": "临时收到一份几百 MB 的 CSV 报表，用 Excel 打不开、写 pandas 又占内存，用 DuckDB 的 `read_csv_auto` 一句 SQL 就能直接查、直接过滤汇总，连分隔符、表头和日期格式都会自动猜好。",
                "result_summary": "写入临时 CSV 后通过 `read_csv_auto` 零配置查回全部 2 行记录。",
                "explain": [
                    {"target": "read_csv_auto('path.csv')", "text": "自动采样文件头部，智能推断分隔符（逗号/分号/制表符）、有没有表头行以及每一列的准确数据类型。"},
                    {"target": "边扫盘边聚合不撑爆内存", "text": "DuckDB 可以流式扫描超过电脑内存大小的超大 CSV，只把最终聚合结果留在内存里。"},
                    {"target": "免 ETL 临时探查神器", "text": "收到新数据先跑两句 `SUMMARIZE SELECT * FROM read_csv_auto(...)`，几秒钟就能摸清全表分布。"}
                ],
                "modify": [
                    {"change": "读取没有表头行的纯数据 CSV", "how": "传入选项：`read_csv_auto('raw.csv', header=false)`，列会被自动命名为 `column0, column1...`。"},
                    {"change": "把坏行跳过或强制某列按文本读（如前导零邮编）", "how": "传入 `ignore_errors=true` 或 `types={'zip_code': 'VARCHAR'}`。"}
                ],
                "limits": "如果文件前几千行都是纯数字、后面突然冒出一行脏文字，自动类型推断可能会报错，遇到脏数据文件应显式传 `all_varchar=true` 或指定 `types`。"
            },
            "sql-select-values": {
                "title": "零建表快速试跑 SQL：用 VALUES 构造临时数据并取回结果",
                "goal": "想验证一段 SQL 写法、做教学示例或写单元测试时，专门建库建表再插数据太麻烦了。本案例在进程内嵌的 DuckDB 连接里直接用 `VALUES` 现场造两行数据并 `fetchall()` 取回 Python 元组。",
                "result_summary": "无需创建物理表，直接从内联 `VALUES` 查出 2 行元组数据。",
                "explain": [
                    {"target": "duckdb.connect() 嵌入式零部署", "text": "像 SQLite 一样直接嵌入在 Python 进程里，不需要装服务、开端口或配账号密码，装完包 `import duckdb` 就能用。"},
                    {"target": "VALUES (...) 现场造测试行", "text": "直接在 SQL 语句里写死几行迷你测试数据，做公式验证和写单元测试极其清爽。"},
                    {"target": "execute(...).fetchall()", "text": "执行 SQL 并把所有结果行一次性取成 Python 元组列表；如果只要第一行可以用 `.fetchone()`。"}
                ],
                "modify": [
                    {"change": "加上条件过滤只取指定行", "how": "在 `VALUES` 后面给列起名并加条件，如 `SELECT * FROM (VALUES (1, 'a'), (2, 'b')) AS t(id, name) WHERE id = 1`。"},
                    {"change": "直接把结果转成字典列表或 pandas 表", "how": "调用 `.df().to_dict(orient='records')` 或 `.pl()`（Polars）。"}
                ],
                "limits": "默认的无参连接属于进程内临时内存库，程序退出后不会留下任何文件；多进程同时写入同一个持久化 `.duckdb` 文件时需注意单写者锁限制。"
            },
            "window-running-sum": {
                "title": "用窗口函数一行算出“按天累计销量”，同时保留每天的原始明细",
                "goal": "普通 `GROUP BY` 会把所有行压缩成一行总数，但看业务增长曲线时，你既想保留每天各自卖了多少，又想在旁边多出一列“截至当天一共累计卖了多少”。SQL 窗口函数（`OVER (ORDER BY day)`）一步就能搞定。",
                "result_summary": "保留每日明细行的同时新增累计销量列，末日累计值准确等于 6。",
                "explain": [
                    {"target": "SUM(qty) OVER (ORDER BY day)", "text": "窗口函数的核心语法：`OVER (...)` 定义了一个“滑动计算窗口”，在不折叠原行数的情况下，把从第一天到当前行的销量逐日累加。"},
                    {"target": "明细与累计同屏对照", "text": "相比先分组再自连接，窗口函数只扫描一次数据，语义直白且执行极快。"},
                    {"target": "还能轻松算排名和环比", "text": "把 `SUM` 换成 `ROW_NUMBER()`（排名）、`LAG()`（取昨天的值算环比）或 `AVG()`（移动平均），语法几乎完全一致。"}
                ],
                "modify": [
                    {"change": "按每个商品各自独立算累计销量", "how": "在括号里加上分区：`SUM(qty) OVER (PARTITION BY sku ORDER BY day)`。"},
                    {"change": "改成“最近 7 天滚动合计”而非从头累计", "how": "加上窗口帧范围：`OVER (ORDER BY day ROWS BETWEEN 6 PRECEDING AND CURRENT ROW)`。"}
                ],
                "limits": "当同一天出现多条相同 `day` 记录时，默认 `RANGE` 帧会把同一天的所有行同时算进累计值；如需严格逐行累加应显式指定 `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`。"
            }
        }
    },
    "data-engineering/sqlalchemy": {
        "taxonomy": [
            {
                "id": "engine",
                "name": "连接数据库与执行原生检查",
                "description": "创建数据库引擎入口并执行最简连通性探测，作为一切数据库操作的起点。",
                "color": "amber",
                "kind": "outcome",
                "groups": [["connect", "创建引擎与连通性"]]
            },
            {
                "id": "orm",
                "name": "用 Python 类操作数据库（ORM 增删改查）",
                "description": "把数据库表映射成普通 Python 类，不用手写繁琐 SQL 也能安全建表、增删改查和联查订单。",
                "color": "mint",
                "kind": "outcome",
                "groups": [["crud", "建表、增改删与主键读取"], ["query", "条件筛选与一对多联查"]]
            },
            {
                "id": "core",
                "name": "不写类的轻量 SQL 表达式（Core）",
                "description": "直接用 `Table`、`insert`、`select` 拼装类型安全的 SQL，适合偏报表或批处理脚本。",
                "color": "blue",
                "kind": "outcome",
                "groups": [["table", "Core 表达式读写"]]
            },
            {
                "id": "common",
                "name": "事务回滚与数据一致性",
                "description": "操作中途出错时一键撤销所有未提交修改，防止留下半截脏数据。",
                "color": "rose",
                "kind": "common",
                "groups": [["tx", "事务与回滚"]]
            }
        ],
        "cases": {
            "core-table-insert-select": {
                "title": "不定义 ORM 类也能安全写库：用 SQLAlchemy Core 插入并查询商品",
                "goal": "如果你只是写数据导入脚本或批处理任务，不想把每张表都包装成一套重型 ORM 类，SQLAlchemy 的 Core 层提供了“用 Python 表达 SQL”的轻量写法，既省去手拼字符串的风险，又比 ORM 内存开销更小。",
                "result_summary": "通过 Core 的 `Table`/`insert`/`select` 成功写入并查回 `sku='A'` 记录。",
                "explain": [
                    {"target": "Table + MetaData", "text": "用纯结构声明数据库表的列名和类型，不绑定任何 Python 业务对象类，非常适合批量 ETL 脚本。"},
                    {"target": "insert(tbl).values(...) 与 select(tbl)", "text": "用链式 Python 函数生成标准 SQL，自动做参数绑定防 SQL 注入，还能跨 SQLite/Postgres/MySQL 无缝切换方言。"},
                    {"target": "with engine.begin() as conn", "text": "自动开启事务并在代码块正常结束时提交，中途抛异常则自动回滚，干净省心。"}
                ],
                "modify": [
                    {"change": "一次批量插入多条商品记录大幅提速", "how": "传入字典列表：`conn.execute(insert(tbl), [{'sku': 'A'}, {'sku': 'B'}])`。"},
                    {"change": "加上条件过滤只查指定商品", "how": "写成 `select(tbl).where(tbl.c.sku == 'A')`（Core 通过 `.c.列名` 访问列）。"}
                ],
                "limits": "Core 层直接返回轻量行对象（`Row`），没有 ORM 的对象身份映射、脏检查和自动关联导航功能。"
            },
            "engine-sqlite-connect": {
                "title": "创建 SQLite 数据库引擎并跑通 `SELECT 1` 连通性探测",
                "goal": "无论后面用不用 ORM，使用 SQLAlchemy 的第一步都是通过 `create_engine` 建好“数据库总开关（Engine）”。本案例连上本地内存 SQLite，执行一句 `SELECT 1` 验证通道畅通并取回标量结果。",
                "result_summary": "成功建立连接并执行 `SELECT 1`，取回整数标量 `1`。",
                "explain": [
                    {"target": "create_engine('sqlite:///:memory:')", "text": "创建数据库引擎入口，内部统一管理连接池和数据库方言；换数据库时通常只需改这一行连接串。"},
                    {"target": "text('SELECT 1')", "text": "SQLAlchemy 2.0 要求所有手写原生 SQL 字符串都必须用 `text()` 包裹，明确区分安全表达式与原生文本。"},
                    {"target": "conn.execute(...).scalar_one()", "text": "当查询只返回一行一列（如计数、版本号、`SELECT 1`）时，用 `.scalar_one()` 直接拿到单个值，不用再去拆元组。"}
                ],
                "modify": [
                    {"change": "把临时内存库改成持久保存到本地文件的数据库", "how": "把连接串改成 `'sqlite:///demo.db'`（相对路径 3 个斜杠，绝对路径 4 个斜杠）。"},
                    {"change": "打印所有底层执行的 SQL 方便新手调试", "how": "初始化时加上 `create_engine(..., echo=True)`，每条实际跑的 SQL 都会打印到终端。"}
                ],
                "limits": "内存库 `sqlite:///:memory:` 的数据只活在当前连接里，程序关闭即清空，且多线程/多连接下默认不共享；真实项目请用文件库或独立数据库服务。"
            },
            "orm-create-insert": {
                "title": "用 Python 类定义用户表，自动建表并插入第一条记录（ORM 入门）",
                "goal": "ORM（对象关系映射）的核心好处是让你把数据库表当成普通 Python 类来写代码。本案例用 SQLAlchemy 2.0 新式 `DeclarativeBase` 声明 `User` 模型，一行命令自动建表，再通过 `Session` 把用户对象存进数据库。",
                "result_summary": "自动创建用户表并成功插入 1 条用户记录落库。",
                "explain": [
                    {"target": "DeclarativeBase + Mapped[str]", "text": "SQLAlchemy 2.0 现代写法：直接用标准 Python 类型注解声明字段类型，编辑器和静态检查工具都能给出精准提示。"},
                    {"target": "Base.metadata.create_all(engine)", "text": "把所有继承了 `Base` 的模型自动翻译成 `CREATE TABLE IF NOT EXISTS` 语句执行，省去手写建表 SQL。"},
                    {"target": "Session.add(...) + session.commit()", "text": "`add` 只是把对象登记到待保存清单，真正调用 `commit()` 时才会打包发给数据库落盘。"}
                ],
                "modify": [
                    {"change": "一次性插入多个用户对象", "how": "改用 `session.add_all([User(name='Ada'), User(name='Bob')])` 后统一 `session.commit()`。"},
                    {"change": "给字段加上唯一约束或默认值", "how": "写成 `email: Mapped[str] = mapped_column(unique=True)` 或 `active: Mapped[bool] = mapped_column(default=True)`。"}
                ],
                "limits": "如果只调用了 `session.add()` 而忘了 `session.commit()`，退出 `with Session(engine)` 时变更会被自动丢弃；此外生产环境表结构变更应使用 Alembic 迁移工具而非 `create_all`。"
            },
            "orm-get-by-pk": {
                "title": "按主键 ID 秒查单条记录：用 Session.get 直接拿回用户对象",
                "goal": "知道某条记录的主键编号（比如“查 1 号用户”）时，不需要写完整的 `select(...).where(User.id == 1)`。本案例用 `session.get(User, 1)` 一行直取实体对象，且能自动命中会话缓存。",
                "result_summary": "成功按主键 `1` 查出并验证用户名为 `Ada`。",
                "explain": [
                    {"target": "session.get(User, 1)", "text": "SQLAlchemy 2.0 推荐的主键直查方法（取代旧版 `session.query(User).get(1)`），语义直白且简洁。"},
                    {"target": "自动命中身份映射（Identity Map）", "text": "如果 1 号用户刚刚已经在同一个 `Session` 里加载过，`session.get` 会直接从内存返回同一对象，连 SQL 都不必重复发。"},
                    {"target": "查不到安全返回 None", "text": "主键不存在时不会直接抛异常崩溃，而是返回 `None`，写 `if user is None:` 处理起来非常顺手。"}
                ],
                "modify": [
                    {"change": "处理查无此人的情况（如接口返回 404）", "how": "判断 `user = session.get(User, uid); if user is None: raise KeyError('用户不存在')`。"},
                    {"change": "查询由两列组成的复合主键", "how": "把第二个参数改成元组：`session.get(OrderItem, (order_id, line_no))`。"}
                ],
                "limits": "`session.get` 只能按主键查找；如果要按邮箱、手机号等非主键字段查单条，应使用 `session.scalar(select(User).where(User.email == ...))`。"
            },
            "orm-join-orders": {
                "title": "建立“用户 → 多笔订单”一对多关联，直接通过属性读取名下订单",
                "goal": "业务系统里表和表之间总有关系（一个用户下过多笔订单）。本案例用 `ForeignKey` 和 `relationship` 把 `User` 和 `Order` 串起来，查到用户后直接访问 `user.orders` 就能拿到她名下全部订单金额。",
                "result_summary": "通过关联属性成功取出 `Ada` 名下的全部 2 笔订单金额列表。",
                "explain": [
                    {"target": "ForeignKey('users.id')", "text": "在订单表里登记外键指向用户表主键，从数据库层面保证每笔订单都有合法归属用户。"},
                    {"target": "relationship(back_populates=...)", "text": "在 Python 对象层面架起双向桥梁：既能从 `user.orders` 拿全部订单，也能从 `order.user` 反查下单人。"},
                    {"target": "级联保存省去手填外键 ID", "text": "往 `user.orders.append(Order(...))` 追加对象后直接 `commit()`，SQLAlchemy 会自动先插用户、拿到新 ID 再填进订单外键。"}
                ],
                "modify": [
                    {"change": "用显式 SQL JOIN 筛选特定金额的订单", "how": "写成 `select(Order).join(User).where(User.name == 'Ada', Order.amount > 10)`。"},
                    {"change": "批量查 100 个用户及其订单时避免 N+1 慢查询", "how": "查询时加上预加载选项：`select(User).options(selectinload(User.orders))`，把 101 条 SQL 压成 2 条。"}
                ],
                "limits": "默认懒加载模式下，必须在 `Session` 尚未关闭前访问 `user.orders`，否则会报 `DetachedInstanceError`；批量遍历子列表时务必配合 `selectinload`/`joinedload` 防止 N+1 性能陷阱。"
            },
            "orm-select-filter": {
                "title": "用 SQLAlchemy 2.0 的 select + where 按条件筛选活跃用户",
                "goal": "从数据库里按条件挑出一批记录是最日常的查询需求。本案例展示 SQLAlchemy 2.0 现代查询风格：用 `select(User).where(...)` 写出清晰易懂的过滤条件，并取出所有活跃用户名。",
                "result_summary": "精准筛出 `active=True` 的活跃用户列表，结果仅包含 `Ada`。",
                "explain": [
                    {"target": "select(User).where(User.active.is_(True))", "text": "SQLAlchemy 2.0 统一采用贴近原生 SQL 的 `select().where()` 写法，替代了旧版复杂的 `session.query()`。"},
                    {"target": "session.scalars(...).all()", "text": "`scalars()` 会自动帮你把每行结果的单元素元组拆包，直接返回干净的 `User` 对象列表。"},
                    {"target": "强类型列属性防拼错", "text": "条件里直接写 `User.active` 类属性，如果手滑把列名拼错，运行前编辑器就能标红提醒。"}
                ],
                "modify": [
                    {"change": "给查出来的结果排序并限制最多返回 10 条", "how": "链式追加 `.order_by(User.name.asc()).limit(10)`。"},
                    {"change": "组合多个筛选条件（且 / 或）", "how": "多个“且”条件直接用逗号分隔 `.where(cond1, cond2)`；“或”条件用 `or_(cond1, cond2)`。"}
                ],
                "limits": "如果会话关闭后还要继续访问模型上未预先加载的关联属性，会触发懒加载报错；返回给外部前建议转成 Pydantic 模型或提前加载所需关系。"
            },
            "orm-update-delete": {
                "title": "修改已存在用户的名字，并安全删除已停用账号",
                "goal": "除了新增和查询，日常业务还离不开“改资料”和“删记录”。本案例演示 ORM 最直观的改删方式：直接给已加载的对象属性赋新值即可触发更新，调用 `session.delete()` 即可删除指定停用账号。",
                "result_summary": "成功把用户名更新为 `Ada2` 并删除 `active=False` 的停用账号，表内最终保留 1 行记录。",
                "explain": [
                    {"target": "直接改属性自动跟踪（脏检查）", "text": "在活跃的 `Session` 里修改 `user.name = 'Ada2'`，SQLAlchemy 会自动记下“这个字段变脏了”，`commit()` 时自动生成精准的 `UPDATE` 语句。"},
                    {"target": "session.delete(obj)", "text": "把某个实体对象标记为待删除；同样要等到 `session.commit()` 才会真正执行 `DELETE` 落库。"},
                    {"target": "同一事务里改删同成同败", "text": "把更新和删除放进同一次 `commit()`，能保证两步要么一起成功，要么一起撤回。"}
                ],
                "modify": [
                    {"change": "无需先查出来，直接按条件批量更新几万行", "how": "用 Core 风格批量语句：`session.execute(update(User).where(User.active == False).values(name='已注销'))`。"},
                    {"change": "用“软删除”替代物理删行防止误删找不回", "how": "不调 `session.delete()`，而是把状态列改成 `user.deleted_at = datetime.utcnow()`。"}
                ],
                "limits": "删除一个还挂着订单的主表用户时，是否连带删除名下订单取决于 `relationship` 的 `cascade` 与数据库外键约束，未配置级联可能触发外键冲突报错。"
            },
            "transaction-rollback": {
                "title": "事务中途出错时一键回滚（rollback），绝不留下半截脏数据",
                "goal": "转账扣了 A 的钱、还没来得及给 B 加钱程序就崩了，或者批量写入中途发现校验失败——这时候就需要数据库“事务（Transaction）”把刚才做了一半的操作全部撤销回原点。本案例演示插入后主动 `rollback`，确认表内依然干干净净。",
                "result_summary": "开启事务写入后执行 `rollback()`，复查表内行数为 `0`，未提交变更被彻底撤销。",
                "explain": [
                    {"target": "事务的原子性（All or Nothing）", "text": "把多条读写打包成一个不可分割的整体：全部成功才 `commit()` 生效，只要有一步失败就 `rollback()` 回到起点。"},
                    {"target": "session.rollback() / conn.rollback()", "text": "立即撤销当前事务里所有尚未提交的插入、更新和删除操作，像从未发生过一样。"},
                    {"target": "推荐 with engine.begin() 自动托管", "text": "用上下文管理器包裹事务时，代码正常跑完自动提交、抛异常自动回滚，比手动写 `try/except` 更不易漏。"}
                ],
                "modify": [
                    {"change": "在长事务里设一个“局部存档点”（Savepoint）", "how": "用 `with session.begin_nested():` 开启子事务，里面出错只回滚这一小步，不影响外层已经成功的操作。"},
                    {"change": "模拟真实业务异常自动触发回滚", "how": "在 `with engine.begin() as conn:` 里插入一行后故意 `raise RuntimeError('boom')`，捕完异常再查库确认行数为 0。"}
                ],
                "limits": "部分数据库（如 MySQL）遇到 `CREATE TABLE`/`ALTER TABLE` 等建表改表（DDL）语句时会隐式强制提交，无法通过普通 `rollback` 撤销。"
            }
        }
    },
    "data-engineering/scikit-learn": {
        "taxonomy": [
            {
                "id": "prep",
                "name": "划分训练/测试集与特征标准化",
                "description": "把原始数据按比例合理切分成学习集与考试卷，并把不同量纲的数值缩放到同一尺码。",
                "color": "amber",
                "kind": "outcome",
                "groups": [["split", "分层划分数据集"], ["scale", "特征标准化缩放"]]
            },
            {
                "id": "model",
                "name": "训练分类模型与组装防泄露流水线",
                "description": "把预处理和分类器串成一条 `Pipeline` 防数据泄露，或用随机森林做非线性分类。",
                "color": "mint",
                "kind": "outcome",
                "groups": [["clf", "随机森林分类"], ["pipe", "一站式流水线（Pipeline）"]]
            },
            {
                "id": "eval",
                "name": "交叉验证评估、混淆矩阵与自动调参",
                "description": "多折交叉打分看模型稳不稳、用混淆矩阵查清哪类容易判错，以及网格搜索找最优超参数。",
                "color": "blue",
                "kind": "outcome",
                "groups": [["cv", "多折交叉验证"], ["search", "自动网格调参"], ["metric", "混淆矩阵诊断"]]
            },
            {
                "id": "common",
                "name": "高维特征压缩降维（PCA）",
                "description": "把多维特征浓缩成 2 个最核心的主成分，方便画图观察或去掉冗余列。",
                "color": "rose",
                "kind": "common",
                "groups": [["reduce", "主成分降维（PCA）"]]
            }
        ],
        "cases": {
            "confusion-matrix": {
                "title": "用混淆矩阵逐类体检：一眼看出模型最容易把哪两类搞混",
                "goal": "光看“总准确率 90%”只能知道大概，却不知道模型到底是把 A 错认成 B，还是漏掉了关键类别 C。本案例算出 3×3 混淆矩阵，行是真实类别、列是模型预测类别，错在哪一目了然。",
                "result_summary": "生成 3×3 混淆矩阵，对角线（预测正确数）非负且清晰展示每类的判对与误判分布。",
                "explain": [
                    {"target": "confusion_matrix(y_true, y_pred)", "text": "一张“真实标签 × 预测标签”的对照表：主对角线上的数字越大越好（全猜对），对角线之外的数字就是具体的翻车记录。"},
                    {"target": "行代表真实，列代表预测", "text": "例如第 1 行第 2 列的数字是 3，就表示“有 3 个本来是第 1 类的样本，被模型错判成了第 2 类”。"},
                    {"target": "比单一准确率更有指导价值", "text": "在医疗筛查或欺诈检测里，“漏报”和“误报”的代价完全不同，必须靠混淆矩阵拆开看。"}
                ],
                "modify": [
                    {"change": "把绝对个数换成百分比召回率更好对比", "how": "加上参数 `confusion_matrix(y_true, y_pred, normalize='true')`，每一行加起来正好等于 1.0。"},
                    {"change": "固定类别顺序并输出完整精确率/召回率报告", "how": "显式传 `labels=[0, 1, 2]`，并配合 `classification_report(y_true, y_pred)` 一起打印。"}
                ],
                "limits": "默认按标签值从小到大排序排列行列；如果某次小样本测试里恰好缺了某个类别，矩阵尺寸会缩小，因此生产代码建议显式传 `labels=...` 固定顺序。"
            },
            "cross-val-score": {
                "title": "做 5 折交叉验证：让数据轮流当考卷，避免一次划分碰运气",
                "goal": "只切一次训练/测试集，可能刚好切到一份特别简单或特别难的测试卷，导致分数忽高忽低。本案例用 `cross_val_score(..., cv=5)` 把数据切成 5 份轮流考试，拿到 5 个分数和更靠谱的平均表现。",
                "result_summary": "返回 5 折各自的验证分数数组，并汇总出更稳健的平均模型表现。",
                "explain": [
                    {"target": "cross_val_score(model, X, y, cv=5)", "text": "自动把数据分成 5 份：每次拿 4 份训练、1 份考试，循环 5 次让每条样本都当过一次考题，彻底消除单次切分运气。"},
                    {"target": "看均值也要看标准差", "text": "5 个分数的均值代表平均实力，波动幅度（`scores.std()`）代表模型稳不稳定；波动很大说明数据量偏少或过拟合。"},
                    {"target": "分类任务默认自动分层", "text": "面对分类器时，`cv=5` 默认使用 `StratifiedKFold`，保证每一折里各类别的比例都和原数据一致。"}
                ],
                "modify": [
                    {"change": "类别不平衡时改用 F1 分数而非准确率", "how": "传入 `scoring='f1_macro'`（多分类）或 `scoring='roc_auc'`（二分类）。"},
                    {"change": "开启多核 CPU 并行加速 5 折计算", "how": "加上参数 `n_jobs=-1`，让电脑所有核心同时跑 5 折。"}
                ],
                "limits": "如果数据里包含标准化等预处理步骤，必须把预处理和模型一起装进 `Pipeline` 再传给 `cross_val_score`，绝不能在交叉验证之前对全量数据先做缩放（会造成数据泄露）。"
            },
            "grid-search-cv": {
                "title": "用 GridSearchCV 自动试遍候选超参数，挑出交叉验证得分最高的那组",
                "goal": "像逻辑回归里的正则强度 `C` 该设 0.1、1 还是 10，靠人手动改一次跑一次太慢且容易看花眼。本案例用网格搜索（`GridSearchCV`）把所有候选值配对交叉验证，一键自动挑出最优参数并可直接预测。",
                "result_summary": "网格搜索完成，`best_params_` 成功选出最优正则参数 `C` 及对应最佳交叉验证得分。",
                "explain": [
                    {"target": "GridSearchCV(estimator, param_grid, cv=...)", "text": "穷举 `param_grid` 字典里的每一种参数组合，对每种组合跑一遍交叉验证，最后选出平均分最高的冠军。"},
                    {"target": "best_params_ 与 best_estimator_", "text": "跑完后 `best_params_` 告诉你哪组参数最强，`best_estimator_` 默认已经用这组最优参数在全部训练数据上重训好了，可直接拿来 `.predict()`。"},
                    {"target": "与 Pipeline 联动调参", "text": "把 `Pipeline` 放进网格搜索时，参数名用双下划线连接步骤名（如 `'clf__C': [0.1, 1, 10]`），零泄露同时调优全流程。"}
                ],
                "modify": [
                    {"change": "同时搜索多个超参数组合", "how": "在 `param_grid` 里追加其他参数（如 `{'C': [0.1, 1, 10], 'solver': ['lbfgs', 'liblinear']}`）。"},
                    {"change": "参数组合多到上百种时改用随机搜索省时间", "how": "换成 `RandomizedSearchCV(..., n_iter=20)`，随机抽 20 组高效摸索，往往能达到接近穷举的效果。"}
                ],
                "limits": "网格搜索的计算量是“所有参数候选数的乘积 × 折数”，参数一多会指数级变慢；且网格搜索应在训练集上跑，最终仍需在留出的独立测试集上做终考。"
            },
            "logreg-pipeline": {
                "title": "用 Pipeline 把“特征缩放 + 逻辑回归”串成一条流水线，从根源防数据泄露",
                "goal": "新手常犯的隐蔽错误是在切分数据前先对整张表做 `StandardScaler`，不小心把测试集的均值和方差“偷看”进了训练过程。本案例用 `Pipeline` 把缩放器和逻辑回归焊成一条流水线，训练和测试一步到位，且绝不泄露。",
                "result_summary": "流水线在独立测试集上取得高于 0.8 的分类准确率，全流程规范无泄露。",
                "explain": [
                    {"target": "Pipeline([('scaler', ...), ('clf', ...)])", "text": "把多个处理步骤按顺序串成一个整体模型：调 `pipe.fit(X_train, y_train)` 时，每一步只在训练集上学习参数；调 `pipe.predict(X_test)` 时，自动用训练集学到的标尺去变换测试集。"},
                    {"target": "彻底杜绝数据泄露（Data Leakage）", "text": "保证测试集信息一丝一毫都不会渗入预处理环节，测出来的分数才是真实上线水平。"},
                    {"target": "部署上线只需保存这一个对象", "text": "用 `joblib.dump(pipe, 'model.joblib')` 打包存盘，上线加载后直接喂原始特征就能出预测，不怕漏掉某步预处理。"}
                ],
                "modify": [
                    {"change": "调整逻辑回归的正则化强度 C", "how": "把流水线里的 `LogisticRegression()` 改成 `LogisticRegression(C=0.5, max_iter=500)`。"},
                    {"change": "用更简短的 make_pipeline 省去给每步起名", "how": "简写为 `make_pipeline(StandardScaler(), LogisticRegression())`。"}
                ],
                "limits": "逻辑回归本质上是线性边界分类器，遇到异或（XOR）或复杂环形分布等高度非线性问题时，可把流水线末尾的分类器无缝换成随机森林或梯度提升树。"
            },
            "pca-reduce": {
                "title": "用主成分分析（PCA）把 4 维特征浓缩成 2 维，保留超 90% 信息量",
                "goal": "特征维度一多，既没法在平面图上画出来看，又可能混着大量高度重复的冗余列。本案例用 PCA 把 4 维花瓣/花萼特征投影到信息量最大的 2 个主方向上，并验证这 2 维就保留了超过 90% 的原始信息方差。",
                "result_summary": "成功将 4 维数据压缩到 2 维，且前 2 个主成分的累计方差解释率（`explained_variance_ratio_` 之和）大于 0.9。",
                "explain": [
                    {"target": "PCA(n_components=2)", "text": "寻找数据变化最剧烈的几个正交方向（主成分），把高维点投影到低维空间里，尽量用最少的维度留住最多的信息。"},
                    {"target": "explained_variance_ratio_", "text": "告诉你压缩后的每一维各自保留了原数据百分之多少的信息量；加起来超过 90% 通常说明降维损失很小。"},
                    {"target": "可视化与去噪两不误", "text": "降到 2 维后就能直接用散点图肉眼观察不同类别有没有聚成团，也能帮下游模型去掉共线噪声。"}
                ],
                "modify": [
                    {"change": "不写死维数，改成“自动保留 95% 信息量”", "how": "把 `n_components=2` 改成小数 `PCA(n_components=0.95)`，让算法自己决定留几维。"},
                    {"change": "各特征单位差异很大时先做标准化再 PCA", "how": "用 `make_pipeline(StandardScaler(), PCA(n_components=2))`，避免数值大的列（如年薪）霸占全部主成分。"}
                ],
                "limits": "PCA 是纯线性降维且会丢失原始特征的可解释性（新维度是原特征的线性组合）；遇到高度弯曲的非线性流形结构时，可视化可改用 t-SNE 或 UMAP。"
            },
            "random-forest-clf": {
                "title": "用随机森林训练非线性分类器：多棵决策树投票，开箱即用表现稳",
                "goal": "面对表格数据分类问题，随机森林（Random Forest）是最受青睐的“万金油”基线模型——不需要提前做特征缩放，能自动捕捉非线性组合关系，也不容易像单棵决策树那样严重过拟合。",
                "result_summary": "成功拟合随机森林模型并输出与测试集等长的类别预测结果。",
                "explain": [
                    {"target": "RandomForestClassifier", "text": "同时训练几十到上百棵各有侧重的决策树，预测新样本时让所有树一起投票，少数服从多数，既准又稳。"},
                    {"target": "对特征量纲不敏感", "text": "因为决策树只看大小顺序切分阈值，所以哪怕一列是“年龄（0–100）”一列是“年薪（十万级）”，不标准化也能直接跑。"},
                    {"target": "自带特征重要度（feature_importances_）", "text": "训练完顺手打印 `clf.feature_importances_`，就能看出哪些特征对分类贡献最大。"}
                ],
                "modify": [
                    {"change": "调整树的数量并固定随机种子保证可复现", "how": "传入 `RandomForestClassifier(n_estimators=100, max_depth=8, random_state=42)`。"},
                    {"change": "输出每个类别的预测概率而不只是硬标签", "how": "把 `clf.predict(X_test)` 换成 `clf.predict_proba(X_test)`，方便业务自行调整拦截阈值。"}
                ],
                "limits": "默认参数虽然开箱不错，但树太深时容易记死训练集噪声且模型文件偏大；大规模表格竞赛或生产排序场景常进一步升级为 LightGBM/XGBoost。"
            },
            "standard-scaler": {
                "title": "用 StandardScaler 把各列特征拉到同一尺码（均值 0、标准差 1）",
                "goal": "如果表格里一列是“房屋面积（100）”、另一列是“卧室数（3）”，距离类算法（KNN、SVM、逻辑回归、神经网络）会被大数值那一列带偏。本案例用 `StandardScaler` 把每列统一标准化成零均值、单位方差。",
                "result_summary": "经过 `fit_transform` 标准化后，各列均值均接近 0、标准差接近 1。",
                "explain": [
                    {"target": "StandardScaler（Z-score 标准化）", "text": "对每一列减去该列均值再除以标准差，把不同单位的特征全部换算成“偏离平均值几个标准差”的统一尺码。"},
                    {"target": "fit_transform vs transform 铁律", "text": "在训练集上调 `fit_transform(X_train)` 学出均值和标准差，在测试集上只能调 `transform(X_test)` 套用训练集的标尺，绝不能对测试集重新 `fit`。"},
                    {"target": "加速梯度下降收敛", "text": "缩放后损失函数的等高线更圆润，逻辑回归和神经网络迭代收敛更快、也更不容易数值不稳定。"}
                ],
                "modify": [
                    {"change": "想把所有数值严格压进 [0, 1] 区间", "how": "把 `StandardScaler()` 换成 `MinMaxScaler()`。"},
                    {"change": "数据里混着极端离群点（如极高收入）", "how": "改用 `RobustScaler()`，它用中位数和四分位距缩放，不会被极端大值拉偏。"}
                ],
                "limits": "包含严重极端异常值的数据用 `StandardScaler` 时，均值和标准差会被异常值拉歪，此时应先截断异常值或换用 `RobustScaler`。"
            },
            "train-test-split": {
                "title": "用分层抽样（stratify）划分训练集与测试集，保证各类比例不失衡",
                "goal": "做机器学习必须留出一份模型从未见过的“独立考卷（测试集）”来检验真实泛化能力。如果直接纯随机切分，小样本里可能出现某一类全分进训练集、测试集里一个没有的尴尬。本案例加上 `stratify=y`，确保两边类别比例完全一致。",
                "result_summary": "按分层抽样切分鸢尾花数据，测试集占约 25% 且三类花的占比与原始数据集严格一致。",
                "explain": [
                    {"target": "train_test_split(X, y, test_size=0.25, random_state=42)", "text": "一行代码把特征矩阵 `X` 和标签 `y` 同步打乱并按比例切开；固定 `random_state` 确保每次重跑切分完全一致。"},
                    {"target": "stratify=y 分层保比例", "text": "按标签 `y` 的原始分布等比抽样——例如原数据正负样本是 1:9，切完后的训练集和测试集也严格保持 1:9。"},
                    {"target": "严守测试集隔离底线", "text": "测试集只用来在最后考一次真实成绩，切记不要拿测试集去反复调参选模型。"}
                ],
                "modify": [
                    {"change": "把测试集比例调成 30%", "how": "把 `test_size=0.25` 改成 `test_size=0.3`。"},
                    {"change": "时间序列数据（如股价、明日销量）如何划分", "how": "绝对不能随机打乱切分（会用未来预测过去），应传 `shuffle=False` 按时间顺序把最近一段留作测试集。"}
                ],
                "limits": "开启 `stratify=y` 时，每个类别至少要有 2 条以上样本才能分进两边，否则会报错；此外时间序列或带用户分组的数据应分别用 `TimeSeriesSplit` 或 `GroupShuffleSplit`。"
            }
        }
    }
}

def main():
    py = sys.executable
    for rel_dir, spec in UPDATES.items():
        d = ROOT / rel_dir
        (d / "content/taxonomy.json").write_text(
            json.dumps(spec["taxonomy"], ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        updated = 0
        for cid, patch in spec["cases"].items():
            cf = d / "content/cases" / f"{cid}.json"
            obj = json.loads(cf.read_text(encoding="utf-8"))
            obj["title"] = patch["title"]
            obj["goal"] = patch["goal"]
            obj["result"]["summary"] = patch["result_summary"]
            obj["explain"] = patch["explain"]
            obj["modify"] = patch["modify"]
            obj["limits"] = patch["limits"]
            cf.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            updated += 1
        r = subprocess.run([py, "scripts/build_content.py"], cwd=d, capture_output=True, text=True)
        print(f"{rel_dir}: updated={updated}, rc={r.returncode}, {(r.stdout or r.stderr).strip()}")
        assert r.returncode == 0
    p2 = subprocess.run([py, "scripts/prepare_pages.py"], cwd=ROOT, capture_output=True, text=True)
    print("prepare_pages:", p2.returncode, (p2.stdout or p2.stderr).strip())
    assert p2.returncode == 0

if __name__ == "__main__":
    main()
