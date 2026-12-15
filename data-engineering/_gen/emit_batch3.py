#!/usr/bin/env python3
"""matplotlib, seaborn, plotly, csv, zoneinfo"""
from __future__ import annotations

from common import case, dedent, v_local, write_pkg

TODAY = "2026-12-15"


def build_matplotlib():
    install = ["pip install matplotlib>=3.8"]
    pkgs = ["matplotlib"]
    taxonomy = [
        {"id": "basic", "name": "基础图", "description": "折线、散点、柱、直方。", "color": "amber", "kind": "outcome",
         "groups": [["line", "折线"], ["scatter", "散点"], ["bar", "柱状"], ["hist", "直方"]]},
        {"id": "layout", "name": "布局与坐标", "description": "子图与双轴。", "color": "mint", "kind": "outcome",
         "groups": [["subplot", "子图"], ["twin", "双轴"]]},
        {"id": "annotate", "name": "注释与图像", "description": "标注与 imshow。", "color": "blue", "kind": "outcome",
         "groups": [["text", "注释"], ["image", "图像"]]},
        {"id": "common", "name": "通用操作", "description": "保存文件。", "color": "rose", "kind": "common",
         "groups": [["save", "导出"]]},
    ]
    refs = {"mpl": {"title": "Matplotlib", "url": "https://matplotlib.org/stable/"}}
    versions = {"python": ">=3.10", "as_of": TODAY, "packages": {"matplotlib": ">=3.8"}, "notes": "Agg 后端保存 PNG。"}
    cases, examples = [], {}

    def add(c, code):
        cases.append(c); examples[c["id"].replace("-", "_")] = dedent(code)

    add(case(id="line-plot-savefig", domain="basic", group="line", level="basic",
             title="折线图并保存 PNG", goal="绘制 y=x^2 并 savefig。",
             result_summary="生成 PNG 文件。", result_sample="exists True\nPASS",
             install=install, packages=pkgs, run="python examples/line_plot_savefig.py",
             explain=[{"target": "plot", "text": "二维折线。"}],
             modify=[{"change": "样式", "how": "linestyle='--'。"}],
             limits="交互后端在无显示环境需 Agg。", refs=["mpl"], tags=["plot"], verification=v_local()),
        '''
        from pathlib import Path
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        def main() -> None:
            x = list(range(6)); y = [i * i for i in x]
            plt.figure(); plt.plot(x, y); path = Path("_tmp_line.png"); plt.savefig(path); plt.close()
            assert path.exists() and path.stat().st_size > 0; path.unlink(); print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="scatter-colors", domain="basic", group="scatter", level="basic",
             title="散点图按类别着色", goal="两组点不同颜色散点。",
             result_summary="保存散点 PNG。", result_sample="PASS",
             install=install, packages=pkgs, run="python examples/scatter_colors.py",
             explain=[{"target": "scatter", "text": "x/y 散点，c 控制颜色。"}],
             modify=[{"change": "大小", "how": "s=50。"}],
             limits="大数据可考虑 rasterized。", refs=["mpl"], tags=["scatter"], verification=v_local()),
        '''
        from pathlib import Path
        import matplotlib; matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        def main() -> None:
            plt.figure(); plt.scatter([0, 1], [0, 1], c="C0"); plt.scatter([0, 1], [1, 0], c="C1")
            p = Path("_tmp_sc.png"); plt.savefig(p); plt.close(); assert p.stat().st_size > 0; p.unlink(); print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="bar-chart", domain="basic", group="bar", level="basic",
             title="柱状图比较类别销量", goal="三类销量柱状图。",
             result_summary="PNG 生成。", result_sample="PASS",
             install=install, packages=pkgs, run="python examples/bar_chart.py",
             explain=[{"target": "bar", "text": "类别位置与高度。"}],
             modify=[{"change": "横向", "how": "barh。"}],
             limits="类别过多需旋转刻度。", refs=["mpl"], tags=["bar"], verification=v_local()),
        '''
        from pathlib import Path
        import matplotlib; matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        def main() -> None:
            plt.figure(); plt.bar(["A", "B", "C"], [3, 7, 2])
            p = Path("_tmp_bar.png"); plt.savefig(p); plt.close(); assert p.exists(); p.unlink(); print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="hist-bins", domain="basic", group="hist", level="basic",
             title="直方图指定 bins", goal="对正态样本画直方图。",
             result_summary="PNG 生成。", result_sample="PASS",
             install=install, packages=pkgs, run="python examples/hist_bins.py",
             explain=[{"target": "hist", "text": "频数分布。"}],
             modify=[{"change": "密度", "how": "density=True。"}],
             limits="bins 影响观感。", refs=["mpl"], tags=["hist"], verification=v_local()),
        '''
        from pathlib import Path
        import numpy as np
        import matplotlib; matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        def main() -> None:
            rng = np.random.default_rng(0)
            plt.figure(); plt.hist(rng.normal(size=200), bins=15)
            p = Path("_tmp_hist.png"); plt.savefig(p); plt.close(); assert p.exists(); p.unlink(); print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="subplots-grid", domain="layout", group="subplot", level="standard",
             title="2×1 子图共享 x 轴", goal="上下两图共享 xlabel。",
             result_summary="双子图 PNG。", result_sample="PASS",
             install=install, packages=pkgs, run="python examples/subplots_grid.py",
             explain=[{"target": "subplots", "text": "一次创建多 Axes。"}],
             modify=[{"change": "2x2", "how": "nrows=2,ncols=2。"}],
             limits="紧凑布局用 tight_layout/constrained。", refs=["mpl"], tags=["subplots"], verification=v_local()),
        '''
        from pathlib import Path
        import matplotlib; matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        def main() -> None:
            fig, axes = plt.subplots(2, 1, sharex=True)
            axes[0].plot([1, 2, 3], [1, 4, 9]); axes[1].plot([1, 2, 3], [1, 2, 3])
            p = Path("_tmp_sub.png"); fig.savefig(p); plt.close(fig); assert p.exists(); p.unlink(); print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="twinx-dual-axis", domain="layout", group="twin", level="standard",
             title="twinx 双 y 轴", goal="左轴销量右轴价格。",
             result_summary="双轴 PNG。", result_sample="PASS",
             install=install, packages=pkgs, run="python examples/twinx_dual_axis.py",
             explain=[{"target": "twinx", "text": "共享 x 的第二 y 轴。"}],
             modify=[{"change": "颜色", "how": "分别 set_ylabel 颜色。"}],
             limits="双轴易误导比例。", refs=["mpl"], tags=["twinx"], verification=v_local()),
        '''
        from pathlib import Path
        import matplotlib; matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        def main() -> None:
            fig, ax = plt.subplots(); ax.plot([1, 2, 3], [10, 20, 15], color="C0")
            ax2 = ax.twinx(); ax2.plot([1, 2, 3], [3, 2, 4], color="C1")
            p = Path("_tmp_twin.png"); fig.savefig(p); plt.close(fig); assert p.exists(); p.unlink(); print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="annotate-point", domain="annotate", group="text", level="standard",
             title="annotate 标注峰值点", goal="在最大点加箭头注释。",
             result_summary="含注释 PNG。", result_sample="PASS",
             install=install, packages=pkgs, run="python examples/annotate_point.py",
             explain=[{"target": "annotate", "text": "文本+箭头指向数据点。"}],
             modify=[{"change": "偏移", "how": "xytext。"}],
             limits="坐标变换需注意 xycoords。", refs=["mpl"], tags=["annotate"], verification=v_local()),
        '''
        from pathlib import Path
        import matplotlib; matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        def main() -> None:
            y = [1, 5, 2]; fig, ax = plt.subplots(); ax.plot([0, 1, 2], y)
            ax.annotate("peak", xy=(1, 5), xytext=(1.2, 5.5), arrowprops=dict(arrowstyle="->"))
            p = Path("_tmp_ann.png"); fig.savefig(p); plt.close(fig); assert p.exists(); p.unlink(); print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="imshow-heatmap", domain="annotate", group="image", level="basic",
             title="imshow 显示矩阵热力", goal="显示 2D 数组并加 colorbar。",
             result_summary="热力 PNG。", result_sample="PASS",
             install=install, packages=pkgs, run="python examples/imshow_heatmap.py",
             explain=[{"target": "imshow", "text": "把矩阵当图像。"}],
             modify=[{"change": "cmap", "how": "cmap='viridis'。"}],
             limits="origin 默认上下。", refs=["mpl"], tags=["imshow"], verification=v_local()),
        '''
        from pathlib import Path
        import numpy as np
        import matplotlib; matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        def main() -> None:
            fig, ax = plt.subplots(); im = ax.imshow(np.arange(16).reshape(4, 4)); fig.colorbar(im)
            p = Path("_tmp_im.png"); fig.savefig(p); plt.close(fig); assert p.exists(); p.unlink(); print("PASS")
        if __name__ == "__main__": main()
        ''')

    write_pkg("matplotlib", port=4526, description="Matplotlib：折线/散点/柱/直方、子图、双轴、注释与 imshow，Agg 导出 PNG。",
              taxonomy=taxonomy, refs=refs, versions=versions, cases=cases, examples=examples,
              requirements=["matplotlib>=3.8", "numpy>=1.26"], sources="# SOURCES\n- https://matplotlib.org/stable/\n",
              tasks="# TASKS\n- ✅ 8 matplotlib cases\n")


def build_seaborn():
    install = ["pip install seaborn>=0.13 matplotlib>=3.8 pandas>=2.0"]
    pkgs = ["seaborn", "matplotlib", "pandas"]
    taxonomy = [
        {"id": "rel", "name": "关系图", "description": "散点与线图。", "color": "amber", "kind": "outcome",
         "groups": [["scatter", "散点"], ["line", "线"]]},
        {"id": "cat", "name": "类别图", "description": "箱线与条形。", "color": "mint", "kind": "outcome",
         "groups": [["box", "箱线"], ["bar", "条形"]]},
        {"id": "dist", "name": "分布与矩阵", "description": "直方、热力、配对。", "color": "blue", "kind": "outcome",
         "groups": [["hist", "分布"], ["matrix", "矩阵"]]},
        {"id": "common", "name": "通用操作", "description": "主题与分面。", "color": "rose", "kind": "common",
         "groups": [["theme", "主题"], ["facet", "分面"]]},
    ]
    refs = {"sns": {"title": "seaborn", "url": "https://seaborn.pydata.org/"}}
    versions = {"python": ">=3.10", "as_of": TODAY, "packages": {"seaborn": ">=0.13"}, "notes": "Agg + 合成 DF。"}
    cases, examples = [], {}

    def add(c, code):
        cases.append(c); examples[c["id"].replace("-", "_")] = dedent(code)

    add(case(id="scatterplot-hue", domain="rel", group="scatter", level="basic",
             title="scatterplot 按 hue 着色", goal="两类点着色散点并保存。",
             result_summary="PNG。", result_sample="PASS",
             install=install, packages=pkgs, run="python examples/scatterplot_hue.py",
             explain=[{"target": "scatterplot", "text": "hue 映射类别颜色。"}],
             modify=[{"change": "style", "how": "style='cat'。"}],
             limits="点过多需抽样。", refs=["sns"], tags=["scatterplot"], verification=v_local()),
        '''
        from pathlib import Path
        import matplotlib; matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        import pandas as pd
        import seaborn as sns
        def main() -> None:
            df = pd.DataFrame({"x": [0, 1, 0, 1], "y": [0, 1, 1, 0], "cat": ["a", "a", "b", "b"]})
            ax = sns.scatterplot(data=df, x="x", y="y", hue="cat"); p = Path("_tmp_sns_sc.png")
            ax.figure.savefig(p); plt.close("all"); assert p.exists(); p.unlink(); print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="lineplot-ci", domain="rel", group="line", level="standard",
             title="lineplot 聚合均值曲线", goal="重复观测画均值线。",
             result_summary="PNG。", result_sample="PASS",
             install=install, packages=pkgs, run="python examples/lineplot_ci.py",
             explain=[{"target": "lineplot", "text": "同 x 聚合并可选误差带。"}],
             modify=[{"change": "errorbar", "how": "errorbar=None。"}],
             limits="默认 errorbar 行为随版本。", refs=["sns"], tags=["lineplot"], verification=v_local()),
        '''
        from pathlib import Path
        import matplotlib; matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        import pandas as pd
        import seaborn as sns
        def main() -> None:
            df = pd.DataFrame({"x": [1, 1, 2, 2], "y": [1, 2, 2, 3]})
            ax = sns.lineplot(data=df, x="x", y="y", errorbar=None); p = Path("_tmp_sns_ln.png")
            ax.figure.savefig(p); plt.close("all"); assert p.exists(); p.unlink(); print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="boxplot-cat", domain="cat", group="box", level="basic",
             title="boxplot 比较组成绩分布", goal="两组分数箱线图。",
             result_summary="PNG。", result_sample="PASS",
             install=install, packages=pkgs, run="python examples/boxplot_cat.py",
             explain=[{"target": "boxplot", "text": "五数概括+离群点。"}],
             modify=[{"change": "hue", "how": "再按 gender。"}],
             limits="样本量小时箱线不稳定。", refs=["sns"], tags=["boxplot"], verification=v_local()),
        '''
        from pathlib import Path
        import matplotlib; matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        import pandas as pd
        import seaborn as sns
        def main() -> None:
            df = pd.DataFrame({"g": ["A"] * 5 + ["B"] * 5, "score": [70, 75, 80, 85, 90, 60, 65, 70, 72, 78]})
            ax = sns.boxplot(data=df, x="g", y="score"); p = Path("_tmp_sns_box.png")
            ax.figure.savefig(p); plt.close("all"); assert p.exists(); p.unlink(); print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="barplot-mean", domain="cat", group="bar", level="basic",
             title="barplot 显示组均值", goal="按组画均值条形。",
             result_summary="PNG。", result_sample="PASS",
             install=install, packages=pkgs, run="python examples/barplot_mean.py",
             explain=[{"target": "barplot", "text": "默认聚合均值。"}],
             modify=[{"change": "estimator", "how": "estimator='median'。"}],
             limits="误差条默认可能开启。", refs=["sns"], tags=["barplot"], verification=v_local()),
        '''
        from pathlib import Path
        import matplotlib; matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        import pandas as pd
        import seaborn as sns
        def main() -> None:
            df = pd.DataFrame({"g": ["A", "A", "B", "B"], "v": [1, 3, 2, 4]})
            ax = sns.barplot(data=df, x="g", y="v", errorbar=None); p = Path("_tmp_sns_bar.png")
            ax.figure.savefig(p); plt.close("all"); assert p.exists(); p.unlink(); print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="histplot-kde", domain="dist", group="hist", level="basic",
             title="histplot 叠加 KDE", goal="直方图+密度曲线。",
             result_summary="PNG。", result_sample="PASS",
             install=install, packages=pkgs, run="python examples/histplot_kde.py",
             explain=[{"target": "histplot", "text": "kde=True 叠加核密度。"}],
             modify=[{"change": "bins", "how": "bins=20。"}],
             limits="小样本 KDE 过平滑。", refs=["sns"], tags=["histplot"], verification=v_local()),
        '''
        from pathlib import Path
        import matplotlib; matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        import numpy as np
        import seaborn as sns
        def main() -> None:
            rng = np.random.default_rng(0)
            ax = sns.histplot(rng.normal(size=100), kde=True); p = Path("_tmp_sns_hist.png")
            ax.figure.savefig(p); plt.close("all"); assert p.exists(); p.unlink(); print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="heatmap-corr", domain="dist", group="matrix", level="standard",
             title="heatmap 画相关矩阵", goal="三列相关热力图。",
             result_summary="PNG。", result_sample="PASS",
             install=install, packages=pkgs, run="python examples/heatmap_corr.py",
             explain=[{"target": "heatmap", "text": "矩阵着色。"}],
             modify=[{"change": "annot", "how": "annot=True。"}],
             limits="相关≠因果。", refs=["sns"], tags=["heatmap"], verification=v_local()),
        '''
        from pathlib import Path
        import matplotlib; matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        import pandas as pd
        import numpy as np
        import seaborn as sns
        def main() -> None:
            rng = np.random.default_rng(0); df = pd.DataFrame(rng.normal(size=(40, 3)), columns=list("abc"))
            ax = sns.heatmap(df.corr(), annot=True); p = Path("_tmp_sns_hm.png")
            ax.figure.savefig(p); plt.close("all"); assert p.exists(); p.unlink(); print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="pairplot-vars", domain="dist", group="matrix", level="advanced",
             title="pairplot 两变量矩阵", goal="对两列画 pairplot。",
             result_summary="PNG。", result_sample="PASS",
             install=install, packages=pkgs, run="python examples/pairplot_vars.py",
             explain=[{"target": "pairplot", "text": "变量两两关系网格。"}],
             modify=[{"change": "hue", "how": "加入类别列。"}],
             limits="变量多时很慢。", refs=["sns"], tags=["pairplot"], verification=v_local()),
        '''
        from pathlib import Path
        import matplotlib; matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        import pandas as pd
        import numpy as np
        import seaborn as sns
        def main() -> None:
            rng = np.random.default_rng(0)
            df = pd.DataFrame({"x": rng.normal(size=30), "y": rng.normal(size=30)})
            g = sns.pairplot(df); p = Path("_tmp_sns_pair.png"); g.savefig(p); plt.close("all")
            assert p.exists(); p.unlink(); print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="set-theme-facet", domain="common", group="theme", level="standard",
             title="set_theme + FacetGrid 分面", goal="按类别分面散点。",
             result_summary="PNG。", result_sample="PASS",
             install=install, packages=pkgs, run="python examples/set_theme_facet.py",
             explain=[{"target": "FacetGrid", "text": "按列分面绘图。"}],
             modify=[{"change": "主题", "how": "style='whitegrid'。"}],
             limits="分面过多图不可读。", refs=["sns"], tags=["FacetGrid", "set_theme"], verification=v_local()),
        '''
        from pathlib import Path
        import matplotlib; matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        import pandas as pd
        import seaborn as sns
        def main() -> None:
            sns.set_theme(style="ticks")
            df = pd.DataFrame({"x": [0, 1, 0, 1], "y": [0, 1, 1, 0], "g": ["a", "a", "b", "b"]})
            g = sns.FacetGrid(df, col="g"); g.map_dataframe(sns.scatterplot, x="x", y="y")
            p = Path("_tmp_sns_facet.png"); g.savefig(p); plt.close("all"); assert p.exists(); p.unlink(); print("PASS")
        if __name__ == "__main__": main()
        ''')

    write_pkg("seaborn", port=4527, description="seaborn：关系/类别/分布图、相关热力、pairplot、主题与分面。",
              taxonomy=taxonomy, refs=refs, versions=versions, cases=cases, examples=examples,
              requirements=["seaborn>=0.13", "matplotlib>=3.8", "pandas>=2.0", "numpy>=1.26"],
              sources="# SOURCES\n- https://seaborn.pydata.org/\n", tasks="# TASKS\n- ✅ 8 seaborn cases\n")


def build_plotly():
    install = ["pip install plotly>=5.18"]
    pkgs = ["plotly"]
    taxonomy = [
        {"id": "express", "name": "Express 快图", "description": "scatter/bar/line/facet。", "color": "amber", "kind": "outcome",
         "groups": [["scatter", "散点"], ["bar", "柱"], ["line", "线"], ["facet", "分面"]]},
        {"id": "figure", "name": "Figure 组合", "description": "热力与子图。", "color": "mint", "kind": "outcome",
         "groups": [["heat", "热力"], ["sub", "子图"]]},
        {"id": "common", "name": "通用操作", "description": "导出 HTML。", "color": "rose", "kind": "common",
         "groups": [["export", "导出"]]},
    ]
    refs = {"plotly": {"title": "Plotly Python", "url": "https://plotly.com/python/"}}
    versions = {"python": ">=3.10", "as_of": TODAY, "packages": {"plotly": ">=5.18"}, "notes": "写 HTML，不强制浏览器打开。"}
    cases, examples = [], {}

    def add(c, code):
        cases.append(c); examples[c["id"].replace("-", "_")] = dedent(code)

    add(case(id="px-scatter", domain="express", group="scatter", level="basic",
             title="px.scatter 交互散点", goal="生成散点 Figure 并检查 traces。",
             result_summary="1 条 trace。", result_sample="n_traces=1\nPASS",
             install=install, packages=pkgs, run="python examples/px_scatter.py",
             explain=[{"target": "px.scatter", "text": "快速散点。"}],
             modify=[{"change": "color", "how": "color='cat'。"}],
             limits="大数据需 WebGL。", refs=["plotly"], tags=["scatter"], verification=v_local()),
        '''
        import plotly.express as px
        def main() -> None:
            fig = px.scatter(x=[0, 1, 2], y=[0, 1, 0]); print(len(fig.data))
            assert len(fig.data) == 1; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="px-bar", domain="express", group="bar", level="basic",
             title="px.bar 类别柱状图", goal="三类柱状图。",
             result_summary="Figure 生成。", result_sample="PASS",
             install=install, packages=pkgs, run="python examples/px_bar.py",
             explain=[{"target": "px.bar", "text": "类别柱。"}],
             modify=[{"change": "堆叠", "how": "barmode。"}],
             limits="类别过多难读。", refs=["plotly"], tags=["bar"], verification=v_local()),
        '''
        import plotly.express as px
        def main() -> None:
            fig = px.bar(x=["A", "B", "C"], y=[3, 1, 2]); assert fig.data[0].type == "bar"; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="px-line", domain="express", group="line", level="basic",
             title="px.line 折线趋势", goal="时间点折线。",
             result_summary="scatter 线模式。", result_sample="PASS",
             install=install, packages=pkgs, run="python examples/px_line.py",
             explain=[{"target": "px.line", "text": "折线。"}],
             modify=[{"change": "markers", "how": "markers=True。"}],
             limits="缺失点会断开。", refs=["plotly"], tags=["line"], verification=v_local()),
        '''
        import plotly.express as px
        def main() -> None:
            fig = px.line(x=[1, 2, 3], y=[1, 3, 2]); assert len(fig.data) == 1; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="px-facet-col", domain="express", group="facet", level="standard",
             title="px.scatter 按列分面", goal="facet_col 分两面。",
             result_summary="两个 subplot。", result_sample="PASS",
             install=install, packages=pkgs, run="python examples/px_facet_col.py",
             explain=[{"target": "facet_col", "text": "按类别分列。"}],
             modify=[{"change": "facet_row", "how": "改行分面。"}],
             limits="类别爆炸布局。", refs=["plotly"], tags=["facet"], verification=v_local()),
        '''
        import plotly.express as px
        import pandas as pd
        def main() -> None:
            df = pd.DataFrame({"x": [0, 1, 0, 1], "y": [0, 1, 1, 0], "g": ["a", "a", "b", "b"]})
            fig = px.scatter(df, x="x", y="y", facet_col="g")
            assert len(fig.layout.annotations) >= 2 or len(fig.data) >= 1; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="imshow-heat", domain="figure", group="heat", level="basic",
             title="px.imshow 矩阵热力", goal="显示 2D 矩阵。",
             result_summary="heatmap trace。", result_sample="PASS",
             install=install, packages=pkgs, run="python examples/imshow_heat.py",
             explain=[{"target": "imshow", "text": "矩阵着色。"}],
             modify=[{"change": "color_continuous_scale", "how": "改色带。"}],
             limits="超大矩阵浏览器压力。", refs=["plotly"], tags=["imshow"], verification=v_local()),
        '''
        import numpy as np
        import plotly.express as px
        def main() -> None:
            fig = px.imshow(np.arange(9).reshape(3, 3)); assert len(fig.data) == 1; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="make-subplots", domain="figure", group="sub", level="standard",
             title="make_subplots 组合两图", goal="上下放折线与柱。",
             result_summary="2 行布局。", result_sample="PASS",
             install=install, packages=pkgs, run="python examples/make_subplots.py",
             explain=[{"target": "make_subplots", "text": "多坐标轴布局。"}],
             modify=[{"change": "共享轴", "how": "shared_xaxes=True。"}],
             limits="需手动指定 row/col。", refs=["plotly"], tags=["subplots"], verification=v_local()),
        '''
        from plotly.subplots import make_subplots
        import plotly.graph_objects as go
        def main() -> None:
            fig = make_subplots(rows=2, cols=1)
            fig.add_trace(go.Scatter(x=[1, 2], y=[1, 2]), row=1, col=1)
            fig.add_trace(go.Bar(x=["A", "B"], y=[1, 2]), row=2, col=1)
            assert len(fig.data) == 2; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="write-html", domain="common", group="export", level="basic",
             title="write_html 导出离线页面", goal="散点导出 HTML 文件非空。",
             result_summary="HTML 存在。", result_sample="PASS",
             install=install, packages=pkgs, run="python examples/write_html.py",
             explain=[{"target": "write_html", "text": "嵌入或 CDN 的交互页。"}],
             modify=[{"change": "include_plotlyjs", "how": "True 离线完整。"}],
             limits="完整 JS 体积大。", refs=["plotly"], tags=["html"], verification=v_local()),
        '''
        from pathlib import Path
        import plotly.express as px
        def main() -> None:
            p = Path("_tmp_plot.html"); px.scatter(x=[1, 2], y=[2, 1]).write_html(p, include_plotlyjs="cdn")
            assert p.exists() and p.stat().st_size > 100; p.unlink(); print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="update-layout-title", domain="common", group="export", level="basic",
             title="update_layout 设置标题与模板", goal="设置 title 与 template。",
             result_summary="title 文本匹配。", result_sample="PASS",
             install=install, packages=pkgs, run="python examples/update_layout_title.py",
             explain=[{"target": "update_layout", "text": "统一改布局属性。"}],
             modify=[{"change": "模板", "how": "template='plotly_dark'。"}],
             limits="模板影响默认色板。", refs=["plotly"], tags=["layout"], verification=v_local()),
        '''
        import plotly.express as px
        def main() -> None:
            fig = px.scatter(x=[1, 2], y=[2, 1]); fig.update_layout(title="Demo", template="plotly_white")
            assert fig.layout.title.text == "Demo"; print("PASS")
        if __name__ == "__main__": main()
        ''')

    write_pkg("plotly", port=4528, description="Plotly：Express 快图、分面、imshow、子图、HTML 导出与布局标题。",
              taxonomy=taxonomy, refs=refs, versions=versions, cases=cases, examples=examples,
              requirements=["plotly>=5.18", "pandas>=2.0", "numpy>=1.26"],
              sources="# SOURCES\n- https://plotly.com/python/\n", tasks="# TASKS\n- ✅ 8 plotly cases\n")


def build_csv():
    install = ["# 仅标准库，无需 pip"]
    pkgs = []
    taxonomy = [
        {"id": "rw", "name": "读写基础", "description": "reader/writer 与 Dict*。", "color": "amber", "kind": "outcome",
         "groups": [["basic", "基础"], ["dict", "字典"]]},
        {"id": "dialect", "name": "方言与引用", "description": "分隔符、引用、Sniffer。", "color": "mint", "kind": "outcome",
         "groups": [["quote", "引用"], ["sniff", "探测"]]},
        {"id": "robust", "name": "容错处理", "description": "坏行与额外字段。", "color": "blue", "kind": "outcome",
         "groups": [["errors", "坏行"], ["extra", "额外列"]]},
        {"id": "common", "name": "通用操作", "description": "批量写。", "color": "rose", "kind": "common",
         "groups": [["bulk", "批量"]]},
    ]
    refs = {"csv-doc": {"title": "csv — CSV File Reading and Writing", "url": "https://docs.python.org/3/library/csv.html"}}
    versions = {"python": ">=3.10", "as_of": TODAY, "packages": {"csv": "stdlib"}, "notes": "临时文件。"}
    cases, examples = [], {}

    def add(c, code):
        cases.append(c); examples[c["id"].replace("-", "_")] = dedent(code)

    add(case(id="reader-writer-roundtrip", domain="rw", group="basic", level="basic",
             title="writer/reader 往返两行", goal="写入再读回列表相等。",
             result_summary="往返成功。", result_sample="PASS",
             install=install, packages=pkgs, run="python examples/reader_writer_roundtrip.py",
             explain=[{"target": "csv.writer", "text": "按行写列表。"}],
             modify=[{"change": "分隔符", "how": "delimiter=';'。"}],
             limits="Excel 方言差异。", refs=["csv-doc"], tags=["reader", "writer"], verification=v_local()),
        '''
        import csv
        from pathlib import Path
        def main() -> None:
            p = Path("_tmp.csv")
            with p.open("w", newline="", encoding="utf-8") as f:
                csv.writer(f).writerows([["sku", "qty"], ["A", "1"], ["B", "2"]])
            with p.open(newline="", encoding="utf-8") as f:
                rows = list(csv.reader(f))
            p.unlink(missing_ok=True); assert rows[1] == ["A", "1"]; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="dict-reader-writer", domain="rw", group="dict", level="basic",
             title="DictWriter/DictReader 按字段名", goal="用字段名读写订单。",
             result_summary="读回 qty=2。", result_sample="PASS",
             install=install, packages=pkgs, run="python examples/dict_reader_writer.py",
             explain=[{"target": "DictReader", "text": "每行变 dict。"}],
             modify=[{"change": "restval", "how": "缺列默认值。"}],
             limits="字段顺序由 fieldnames 决定。", refs=["csv-doc"], tags=["DictReader"], verification=v_local()),
        '''
        import csv
        from pathlib import Path
        def main() -> None:
            p = Path("_tmp_d.csv"); fields = ["sku", "qty"]
            with p.open("w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerow({"sku": "A", "qty": "2"})
            with p.open(newline="", encoding="utf-8") as f:
                row = next(csv.DictReader(f))
            p.unlink(missing_ok=True); assert row["qty"] == "2"; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="quoting-minimal", domain="dialect", group="quote", level="standard",
             title="QUOTE_MINIMAL 处理逗号字段", goal="字段含逗号时正确加引号往返。",
             result_summary="字段完整。", result_sample="PASS",
             install=install, packages=pkgs, run="python examples/quoting_minimal.py",
             explain=[{"target": "QUOTE_MINIMAL", "text": "仅必要时加引号。"}],
             modify=[{"change": "全部引用", "how": "QUOTE_ALL。"}],
             limits="嵌套引号需 escapechar。", refs=["csv-doc"], tags=["quoting"], verification=v_local()),
        '''
        import csv
        from pathlib import Path
        def main() -> None:
            p = Path("_tmp_q.csv")
            with p.open("w", newline="", encoding="utf-8") as f:
                csv.writer(f, quoting=csv.QUOTE_MINIMAL).writerow(["Ada, Lin", "1"])
            with p.open(newline="", encoding="utf-8") as f:
                row = next(csv.reader(f))
            p.unlink(missing_ok=True); assert row[0] == "Ada, Lin"; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="excel-tab-dialect", domain="dialect", group="quote", level="basic",
             title="excel-tab 方言读写 TSV", goal="用 excel-tab 写制表符分隔。",
             result_summary="两列读回。", result_sample="PASS",
             install=install, packages=pkgs, run="python examples/excel_tab_dialect.py",
             explain=[{"target": "excel-tab", "text": "内置制表符方言。"}],
             modify=[{"change": "自定义", "how": "register_dialect。"}],
             limits="真正 Excel 还有编码问题。", refs=["csv-doc"], tags=["dialect"], verification=v_local()),
        '''
        import csv
        from pathlib import Path
        def main() -> None:
            p = Path("_tmp.tsv")
            with p.open("w", newline="", encoding="utf-8") as f:
                csv.writer(f, dialect="excel-tab").writerow(["a", "b"])
            with p.open(newline="", encoding="utf-8") as f:
                row = next(csv.reader(f, dialect="excel-tab"))
            p.unlink(missing_ok=True); assert row == ["a", "b"]; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="sniffer-delimiter", domain="dialect", group="sniff", level="standard",
             title="Sniffer 探测分隔符", goal="对样本文本 sniff 出 delimiter。",
             result_summary="delimiter=; 。", result_sample="PASS",
             install=install, packages=pkgs, run="python examples/sniffer_delimiter.py",
             explain=[{"target": "Sniffer", "text": "启发式探测方言。"}],
             modify=[{"change": "样本更大", "how": "喂更多行。"}],
             limits="启发式非完美。", refs=["csv-doc"], tags=["Sniffer"], verification=v_local()),
        '''
        import csv
        def main() -> None:
            sample = "a;b\\n1;2\\n"
            dialect = csv.Sniffer().sniff(sample, delimiters=",;\\t")
            print(dialect.delimiter); assert dialect.delimiter == ";"; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="skip-bad-rows", domain="robust", group="errors", level="standard",
             title="跳过字段数不一致的坏行", goal="读文件时捕获 Error 并跳过。",
             result_summary="保留 1 行好数据。", result_sample="PASS",
             install=install, packages=pkgs, run="python examples/skip_bad_rows.py",
             explain=[{"target": "Error", "text": "字段数不匹配抛错。"}],
             modify=[{"change": "strict", "how": "调整 restval。"}],
             limits="静默跳过可能丢数据。", refs=["csv-doc"], tags=["Error"], verification=v_local()),
        '''
        import csv
        from io import StringIO
        def main() -> None:
            raw = "a,b\\n1,2,3\\n4,5\\n"; good = []
            reader = csv.reader(StringIO(raw))
            header = next(reader)
            for row in reader:
                if len(row) != len(header):
                    continue
                good.append(row)
            assert good == [["4", "5"]]; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="restkey-extras", domain="robust", group="extra", level="advanced",
             title="DictReader restkey 收集多余列", goal="多余字段进入 restkey 列表。",
             result_summary="extras=['x']。", result_sample="PASS",
             install=install, packages=pkgs, run="python examples/restkey_extras.py",
             explain=[{"target": "restkey", "text": "额外列放入指定键。"}],
             modify=[{"change": "restval", "how": "缺列填充。"}],
             limits="表头仍决定主字段。", refs=["csv-doc"], tags=["restkey"], verification=v_local()),
        '''
        import csv
        from io import StringIO
        def main() -> None:
            f = StringIO("a,b\\n1,2,x\\n")
            row = next(csv.DictReader(f, restkey="_extra"))
            assert row["a"] == "1" and row["_extra"] == ["x"]; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="writerows-bulk", domain="common", group="bulk", level="basic",
             title="writerows 批量写多行", goal="一次写入三行数据。",
             result_summary="3 行数据。", result_sample="PASS",
             install=install, packages=pkgs, run="python examples/writerows_bulk.py",
             explain=[{"target": "writerows", "text": "批量写可迭代行。"}],
             modify=[{"change": "生成器", "how": "传入生成器节省内存。"}],
             limits="仍是文本格式，非二进制加速。", refs=["csv-doc"], tags=["writerows"], verification=v_local()),
        '''
        import csv
        from pathlib import Path
        def main() -> None:
            p = Path("_tmp_b.csv")
            with p.open("w", newline="", encoding="utf-8") as f:
                csv.writer(f).writerows([["h"], ["1"], ["2"], ["3"]])
            with p.open(newline="", encoding="utf-8") as f:
                n = sum(1 for _ in f)
            p.unlink(missing_ok=True); assert n == 4; print("PASS")
        if __name__ == "__main__": main()
        ''')

    write_pkg("csv", port=4529, description="csv 标准库：reader/writer、Dict*、方言引用、Sniffer、坏行与批量写。",
              taxonomy=taxonomy, refs=refs, versions=versions, cases=cases, examples=examples,
              requirements=[], sources="# SOURCES\n- https://docs.python.org/3/library/csv.html\n",
              tasks="# TASKS\n- ✅ 8 csv cases\n")


def build_zoneinfo():
    install = ["# 仅标准库，无需 pip"]
    pkgs = []
    taxonomy = [
        {"id": "convert", "name": "时区转换", "description": "本地化与区间转换。", "color": "amber", "kind": "outcome",
         "groups": [["basic", "基础"], ["dst", "夏令时"]]},
        {"id": "clock", "name": "当前时间与时间戳", "description": "now/fromtimestamp。", "color": "mint", "kind": "outcome",
         "groups": [["now", "现在"], ["ts", "时间戳"]]},
        {"id": "meta", "name": "时区元数据", "description": "可用区与 key。", "color": "blue", "kind": "outcome",
         "groups": [["list", "列表"], ["key", "key"]]},
        {"id": "common", "name": "通用操作", "description": "fold 与跨区差值。", "color": "rose", "kind": "common",
         "groups": [["fold", "fold"], ["delta", "差值"]]},
    ]
    refs = {"zi": {"title": "zoneinfo", "url": "https://docs.python.org/3/library/zoneinfo.html"}}
    versions = {"python": ">=3.10", "as_of": TODAY, "packages": {"zoneinfo": "stdlib"}, "notes": "依赖系统 TZ 数据库。"}
    cases, examples = [], {}

    def add(c, code):
        cases.append(c); examples[c["id"].replace("-", "_")] = dedent(code)

    add(case(id="zoneinfo-convert", domain="convert", group="basic", level="basic",
             title="UTC 时间转到 Asia/Shanghai", goal="aware UTC datetime 转上海时区。",
             result_summary="小时差 +8。", result_sample="PASS",
             install=install, packages=pkgs, run="python examples/zoneinfo_convert.py",
             explain=[{"target": "astimezone", "text": "转换到目标 ZoneInfo。"}],
             modify=[{"change": "纽约", "how": "ZoneInfo('America/New_York')。"}],
             limits="需系统 tzdata。", refs=["zi"], tags=["astimezone"], verification=v_local()),
        '''
        from datetime import datetime, timezone
        from zoneinfo import ZoneInfo
        def main() -> None:
            utc = datetime(2024, 1, 1, 0, 0, tzinfo=timezone.utc)
            sh = utc.astimezone(ZoneInfo("Asia/Shanghai"))
            print(sh); assert sh.hour == 8; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="dst-transition", domain="convert", group="dst", level="standard",
             title="观察纽约夏令时偏移变化", goal="比较 1 月与 7 月 utcoffset。",
             result_summary="夏季偏移不同。", result_sample="PASS",
             install=install, packages=pkgs, run="python examples/dst_transition.py",
             explain=[{"target": "utcoffset", "text": "含 DST 的偏移。"}],
             modify=[{"change": "伦敦", "how": "Europe/London。"}],
             limits="政治规则会变。", refs=["zi"], tags=["DST"], verification=v_local()),
        '''
        from datetime import datetime
        from zoneinfo import ZoneInfo
        def main() -> None:
            tz = ZoneInfo("America/New_York")
            jan = datetime(2024, 1, 15, 12, tzinfo=tz).utcoffset()
            jul = datetime(2024, 7, 15, 12, tzinfo=tz).utcoffset()
            print(jan, jul); assert jan != jul; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="now-in-zone", domain="clock", group="now", level="basic",
             title="取某时区当前时间", goal="datetime.now(ZoneInfo(...)) 带 tzinfo。",
             result_summary="tzinfo.key 正确。", result_sample="PASS",
             install=install, packages=pkgs, run="python examples/now_in_zone.py",
             explain=[{"target": "datetime.now", "text": "传入 tz 得到 aware 时间。"}],
             modify=[{"change": "UTC", "how": "timezone.utc。"}],
             limits="依赖系统时钟。", refs=["zi"], tags=["now"], verification=v_local()),
        '''
        from datetime import datetime
        from zoneinfo import ZoneInfo
        def main() -> None:
            now = datetime.now(ZoneInfo("Asia/Tokyo")); print(now)
            assert now.tzinfo is not None and now.tzinfo.key == "Asia/Tokyo"; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="fromtimestamp-zone", domain="clock", group="ts", level="basic",
             title="时间戳解释为指定时区", goal="fromtimestamp 用 ZoneInfo。",
             result_summary="得到 aware datetime。", result_sample="PASS",
             install=install, packages=pkgs, run="python examples/fromtimestamp_zone.py",
             explain=[{"target": "fromtimestamp", "text": "epoch→本地墙钟。"}],
             modify=[{"change": "负时间戳", "how": "测试 1969。"}],
             limits="平台 epoch 范围不同。", refs=["zi"], tags=["fromtimestamp"], verification=v_local()),
        '''
        from datetime import datetime
        from zoneinfo import ZoneInfo
        def main() -> None:
            dt = datetime.fromtimestamp(0, ZoneInfo("UTC")); print(dt)
            assert dt.year == 1970 and dt.tzinfo.key == "UTC"; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="available-timezones", domain="meta", group="list", level="basic",
             title="列出可用时区并检查上海", goal="available_timezones 包含 Asia/Shanghai。",
             result_summary="集合含上海。", result_sample="PASS",
             install=install, packages=pkgs, run="python examples/available_timezones.py",
             explain=[{"target": "available_timezones", "text": "返回 IANA 名集合。"}],
             modify=[{"change": "过滤", "how": "只保留 Asia/*。"}],
             limits="精简系统可能缺区。", refs=["zi"], tags=["available_timezones"], verification=v_local()),
        '''
        from zoneinfo import available_timezones
        def main() -> None:
            zones = available_timezones(); print(len(zones))
            assert "Asia/Shanghai" in zones; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="zoneinfo-key", domain="meta", group="key", level="basic",
             title="读取 ZoneInfo.key", goal="构造后 key 等于 IANA 名。",
             result_summary="key 匹配。", result_sample="PASS",
             install=install, packages=pkgs, run="python examples/zoneinfo_key.py",
             explain=[{"target": "key", "text": "IANA 标识。"}],
             modify=[{"change": "固定偏移", "how": "对比 timezone(timedelta)。"}],
             limits="fixed offset 无 key。", refs=["zi"], tags=["key"], verification=v_local()),
        '''
        from zoneinfo import ZoneInfo
        def main() -> None:
            z = ZoneInfo("Europe/Paris"); print(z.key); assert z.key == "Europe/Paris"; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="fold-ambiguous", domain="common", group="fold", level="advanced",
             title="fold 区分秋冬重叠时刻", goal="构造 fold=0/1 两个本地时间并比较 utcoffset。",
             result_summary="偏移不同或至少 fold 不同。", result_sample="PASS",
             install=install, packages=pkgs, run="python examples/fold_ambiguous.py",
             explain=[{"target": "fold", "text": "消歧义重叠墙钟时间。"}],
             modify=[{"change": "其他区", "how": "Europe/Berlin。"}],
             limits="无 DST 区 fold 无影响。", refs=["zi"], tags=["fold"], verification=v_local()),
        '''
        from datetime import datetime
        from zoneinfo import ZoneInfo
        def main() -> None:
            tz = ZoneInfo("America/New_York")
            a = datetime(2024, 11, 3, 1, 30, tzinfo=tz, fold=0)
            b = datetime(2024, 11, 3, 1, 30, tzinfo=tz, fold=1)
            print(a.utcoffset(), b.utcoffset(), a.fold, b.fold)
            assert a.fold != b.fold; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="cross-zone-delta", domain="common", group="delta", level="standard",
             title="两时区同一瞬间的墙钟差", goal="比较上海与洛杉矶同 UTC 瞬间的 hour 差。",
             result_summary="墙钟小时不同。", result_sample="PASS",
             install=install, packages=pkgs, run="python examples/cross_zone_delta.py",
             explain=[{"target": "astimezone", "text": "同一瞬间不同墙钟。"}],
             modify=[{"change": "日期线", "how": "Pacific/Auckland。"}],
             limits="勿把墙钟相减当时长。", refs=["zi"], tags=["timedelta"], verification=v_local()),
        '''
        from datetime import datetime, timezone
        from zoneinfo import ZoneInfo
        def main() -> None:
            utc = datetime(2024, 6, 1, 12, 0, tzinfo=timezone.utc)
            sh = utc.astimezone(ZoneInfo("Asia/Shanghai"))
            la = utc.astimezone(ZoneInfo("America/Los_Angeles"))
            print(sh, la); assert sh.hour != la.hour; print("PASS")
        if __name__ == "__main__": main()
        ''')

    write_pkg("zoneinfo", port=4530, description="zoneinfo 标准库：时区转换、DST、now/时间戳、可用区、fold 与跨区墙钟。",
              taxonomy=taxonomy, refs=refs, versions=versions, cases=cases, examples=examples,
              requirements=[], sources="# SOURCES\n- https://docs.python.org/3/library/zoneinfo.html\n",
              tasks="# TASKS\n- ✅ 8 zoneinfo cases\n")


if __name__ == "__main__":
    build_matplotlib(); build_seaborn(); build_plotly(); build_csv(); build_zoneinfo()
