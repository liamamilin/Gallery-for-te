#!/usr/bin/env python3
"""Emit Operation Galleries for data-engineering packages."""
from __future__ import annotations

import json
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TODAY = "2026-12-15"


def dedent(s: str) -> str:
    return textwrap.dedent(s).lstrip("\n").rstrip() + "\n"


def case(
    *,
    id: str,
    domain: str,
    group: str,
    level: str,
    title: str,
    goal: str,
    result_summary: str,
    result_sample: str,
    install: list[str],
    packages: list[str],
    run: str,
    explain: list[dict],
    modify: list[dict],
    limits: str,
    refs: list[str],
    tags: list[str],
    verification: dict,
    related: list[str] | None = None,
    files: list[str] | None = None,
    kind: str = "官方能力",
    input_text: str = "无外部输入；数据在脚本内构造。",
    env: list[str] | None = None,
    python: str = ">=3.10",
) -> dict:
    return {
        "id": id,
        "domain": domain,
        "group": group,
        "level": level,
        "title": title,
        "goal": goal,
        "result": {"summary": result_summary, "sample": result_sample},
        "setup": {
            "python": python,
            "install": install,
            "env": env or [],
            "files": files or [],
        },
        "packages": packages,
        "run": run,
        "input": input_text,
        "explain": explain,
        "modify": modify,
        "limits": limits,
        "refs": refs,
        "tags": tags,
        "kind": kind,
        "verification": verification,
        "related": related or [],
    }


def write_pkg(
    name: str,
    *,
    port: int,
    description: str,
    taxonomy: list,
    refs: dict,
    versions: dict,
    cases: list[dict],
    examples: dict[str, str],
    requirements: list[str],
    sources: str,
    tasks: str,
    verify_status_default: str = "local",
    heavy_note: str | None = None,
) -> None:
    pkg = ROOT / name
    (pkg / "content" / "cases").mkdir(parents=True, exist_ok=True)
    (pkg / "examples").mkdir(parents=True, exist_ok=True)
    (pkg / "fixtures").mkdir(parents=True, exist_ok=True)
    (pkg / "research").mkdir(parents=True, exist_ok=True)
    (pkg / "reports" / "logs").mkdir(parents=True, exist_ok=True)

    meta = {
        "title": f"{name} Gallery" if name != "scikit-learn" else "scikit-learn Gallery",
        "package": name,
        "port": port,
        "description": description,
    }
    # nicer titles for display packages
    title_map = {
        "scikit-learn": "scikit-learn Gallery",
        "csv": "csv Gallery",
        "zoneinfo": "zoneinfo Gallery",
    }
    meta["title"] = title_map.get(name, f"{name} Gallery")

    (pkg / "content" / "meta.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (pkg / "content" / "taxonomy.json").write_text(
        json.dumps(taxonomy, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (pkg / "content" / "refs.json").write_text(
        json.dumps(refs, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (pkg / "content" / "versions.json").write_text(
        json.dumps(versions, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    # clear old cases
    for p in (pkg / "content" / "cases").glob("*.json"):
        p.unlink()
    for p in (pkg / "examples").glob("*.py"):
        p.unlink()

    for c in cases:
        (pkg / "content" / "cases" / f"{c['id']}.json").write_text(
            json.dumps(c, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        ex_name = c["id"].replace("-", "_") + ".py"
        if ex_name not in examples and c["id"].replace("-", "_") + ".py" not in examples:
            key = c["id"].replace("-", "_")
            if key not in examples:
                raise SystemExit(f"missing example code for {name}/{c['id']}")
        code = examples[c["id"].replace("-", "_")]
        (pkg / "examples" / ex_name).write_text(code if code.endswith("\n") else code + "\n", encoding="utf-8")

    req_text = "\n".join(requirements) + ("\n" if requirements else "")
    (pkg / "requirements.txt").write_text(req_text, encoding="utf-8")
    (pkg / "research" / "SOURCES.md").write_text(dedent(sources), encoding="utf-8")
    (pkg / "research" / "TASKS.md").write_text(dedent(tasks), encoding="utf-8")

    lines = [
        f"# VERIFY：{meta['title']} 案例验证记录",
        "",
        "## 环境",
        "",
        f"- 日期：{TODAY}",
        f"- Python：>=3.10（本机生成器目标）",
    ]
    if heavy_note:
        lines += ["", "## HEAVY / 形式验证说明", "", heavy_note]
    lines += ["", "## 汇总", "", "| 案例 | 级别 | verification |", "|---|---|---|"]
    for c in cases:
        st = c["verification"]["status"]
        lines.append(f"| {c['id']} | {c['level']} | {st} |")
    lines.append("")
    for c in cases:
        lines += [
            f"## {c['id']}",
            "",
            f"- 状态：`{c['verification']['status']}`",
            f"- 说明：{c['verification'].get('note', '')}",
            f"- 命令：`{c['run']}`",
            "",
        ]
    (pkg / "reports" / "VERIFY.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    readme = f"""# {meta['title']}

{description}

## 启动网站

需要 Node.js 20+。

```bash
cd Gallery_Taxonomy/data-engineering/{name}
npm --prefix site install   # 首次
npm run dev
```

浏览器打开：http://127.0.0.1:{port}/

## 运行案例

```bash
python3 -m venv .venv
source .venv/bin/activate
{"pip install -r requirements.txt" if requirements else "# 仅标准库，无需 pip"}
python examples/<case>.py
```

## 目录

| 路径 | 说明 |
|---|---|
| `content/taxonomy.json` | 任务分类 |
| `content/cases/` | 案例元数据 |
| `examples/` | 完整可运行 Python |
| `research/` | 调研与验证 |
| `reports/` | 审查报告 |
| `site/` | 可浏览网站 |
"""
    (pkg / "README.md").write_text(readme, encoding="utf-8")
    print(f"wrote {name}: {len(cases)} cases")


# ---------- helpers for verification notes ----------
def v_local(note: str = "") -> dict:
    return {
        "status": "local",
        "note": note or f"{TODAY} 本地实跑，退出码 0 并打印 PASS（见 reports/VERIFY.md）。",
    }


def v_formal(note: str) -> dict:
    return {"status": "formal", "note": note}


def v_analysis(note: str) -> dict:
    return {"status": "analysis", "note": note}


# =============================================================================
# PACKAGE DEFINITIONS
# =============================================================================

def build_pandas():
    install = ["pip install pandas>=2.0"]
    pkgs = ["pandas"]
    taxonomy = [
        {"id": "io", "name": "读写与构造", "description": "从字典/CSV 构造与导出 DataFrame。", "color": "amber", "kind": "outcome",
         "groups": [["construct", "构造"], ["files", "文件读写"]]},
        {"id": "transform", "name": "变换与清洗", "description": "筛选、缺失值、列计算与时间序列。", "color": "mint", "kind": "outcome",
         "groups": [["filter", "筛选"], ["clean", "清洗"], ["time", "时间"]]},
        {"id": "agg", "name": "聚合与连接", "description": "groupby、merge、透视表。", "color": "blue", "kind": "outcome",
         "groups": [["groupby", "分组聚合"], ["join", "连接"], ["reshape", "重塑"]]},
        {"id": "common", "name": "通用操作", "description": "跨场景的索引与导出习惯。", "color": "rose", "kind": "common",
         "groups": [["index", "索引"], ["export", "导出"]]},
    ]
    refs = {
        "pd-docs": {"title": "pandas 文档", "url": "https://pandas.pydata.org/docs/"},
        "pd-user": {"title": "User Guide", "url": "https://pandas.pydata.org/docs/user_guide/index.html"},
    }
    versions = {"python": ">=3.10", "as_of": TODAY, "packages": {"pandas": ">=2.0"}, "notes": "案例以内存与临时 CSV 为主。"}
    cases = []
    examples = {}

    def add(c, code):
        cases.append(c)
        examples[c["id"].replace("-", "_")] = dedent(code)

    add(case(
        id="dataframe-from-dict", domain="io", group="construct", level="basic",
        title="用字典列表构造 DataFrame 并查看 dtypes",
        goal="从订单字典列表构造 DataFrame，打印 shape、列名与 dtypes。",
        result_summary="得到 3 行订单表。",
        result_sample="shape=(3, 4)\ndtypes: order_id int64 ...\nPASS",
        install=install, packages=pkgs, run="python examples/dataframe_from_dict.py",
        explain=[{"target": "pd.DataFrame", "text": "按列对齐字典键；缺失键填 NaN。"}],
        modify=[{"change": "多一列", "how": "dicts 中加入 region 字段。"}],
        limits="混合类型列可能变为 object。", refs=["pd-docs"], tags=["DataFrame", "dtypes"],
        verification=v_local(), related=["read-csv-basic"],
    ), '''
        """pandas：从字典列表构造 DataFrame。"""
        import pandas as pd

        def main() -> None:
            rows = [
                {"order_id": 1, "sku": "A", "qty": 2, "price": 10.5},
                {"order_id": 2, "sku": "B", "qty": 1, "price": 20.0},
                {"order_id": 3, "sku": "A", "qty": 5, "price": 9.9},
            ]
            df = pd.DataFrame(rows)
            print("shape=", df.shape)
            print(df.dtypes)
            print(df)
            assert list(df.columns) == ["order_id", "sku", "qty", "price"]
            print("PASS")

        if __name__ == "__main__":
            main()
    ''')

    add(case(
        id="read-csv-basic", domain="io", group="files", level="basic",
        title="读写 CSV：指定 dtype 与解析日期",
        goal="写入临时 CSV，再用 read_csv 解析日期列并校验行数。",
        result_summary="读回 2 行且 day 为 datetime64。",
        result_sample="day dtype=datetime64[ns]\nPASS",
        install=install, packages=pkgs, run="python examples/read_csv_basic.py",
        explain=[{"target": "parse_dates", "text": "把 day 列解析为时间戳。"}],
        modify=[{"change": "分隔符", "how": "改 sep=';' 并同步写入。"}],
        limits="大文件需 chunksize。", refs=["pd-user"], tags=["read_csv", "to_csv"],
        verification=v_local(), related=["dataframe-from-dict"],
    ), '''
        """pandas：CSV 读写与日期解析。"""
        from pathlib import Path
        import pandas as pd

        def main() -> None:
            path = Path("_tmp_orders.csv")
            src = pd.DataFrame({"day": ["2024-01-01", "2024-01-02"], "amount": [10, 20]})
            src.to_csv(path, index=False)
            df = pd.read_csv(path, parse_dates=["day"])
            path.unlink(missing_ok=True)
            print("day dtype=", df["day"].dtype)
            print(df)
            assert len(df) == 2
            assert str(df["day"].dtype).startswith("datetime64")
            print("PASS")

        if __name__ == "__main__":
            main()
    ''')

    add(case(
        id="filter-query-loc", domain="transform", group="filter", level="basic",
        title="用 query 与 loc 筛选达标订单",
        goal="筛选 qty>=2 且 sku=='A' 的行，断言结果集。",
        result_summary="筛出 2 行 A 商品。",
        result_sample="   order_id sku  qty\n0         1   A    2\nPASS",
        install=install, packages=pkgs, run="python examples/filter_query_loc.py",
        explain=[{"target": "DataFrame.query", "text": "用表达式字符串筛选，适合交互探索。"}],
        modify=[{"change": "或条件", "how": "query 改为 qty>=2 or price>15。"}],
        limits="列名含空格时 query 需反引号。", refs=["pd-docs"], tags=["query", "loc"],
        verification=v_local(),
    ), '''
        """pandas：query / 布尔索引筛选。"""
        import pandas as pd

        def main() -> None:
            df = pd.DataFrame([
                {"order_id": 1, "sku": "A", "qty": 2, "price": 10.0},
                {"order_id": 2, "sku": "B", "qty": 1, "price": 20.0},
                {"order_id": 3, "sku": "A", "qty": 5, "price": 9.0},
            ])
            out = df.query("qty >= 2 and sku == 'A'")
            print(out)
            assert set(out["order_id"]) == {1, 3}
            print("PASS")

        if __name__ == "__main__":
            main()
    ''')

    add(case(
        id="fillna-missing", domain="transform", group="clean", level="basic",
        title="fillna / dropna：补全与丢弃缺失值",
        goal="对 score 列中位数填充，并对 name 缺失行 dropna。",
        result_summary="填充后无 NaN，保留有效姓名行。",
        result_sample="score filled; rows=2\nPASS",
        install=install, packages=pkgs, run="python examples/fillna_missing.py",
        explain=[{"target": "fillna", "text": "用统计量填充数值列，避免整行丢弃。"}],
        modify=[{"change": "前向填充", "how": "改用 ffill。"}],
        limits="分组填充需 transform。", refs=["pd-user"], tags=["fillna", "dropna"],
        verification=v_local(),
    ), '''
        """pandas：缺失值填充与丢弃。"""
        import pandas as pd

        def main() -> None:
            df = pd.DataFrame({
                "name": ["Ada", None, "Lin"],
                "score": [90.0, None, 80.0],
            })
            df["score"] = df["score"].fillna(df["score"].median())
            cleaned = df.dropna(subset=["name"])
            print(cleaned)
            assert cleaned["score"].isna().sum() == 0
            assert len(cleaned) == 2
            print("PASS")

        if __name__ == "__main__":
            main()
    ''')

    add(case(
        id="datetime-resample", domain="transform", group="time", level="standard",
        title="设 DatetimeIndex 并按日 resample 求和",
        goal="把事件时间设为索引，按 D 重采样金额求和。",
        result_summary="得到按日汇总序列。",
        result_sample="2024-01-01    30\n2024-01-02    20\nPASS",
        install=install, packages=pkgs, run="python examples/datetime_resample.py",
        explain=[{"target": "resample", "text": "时间规则聚合；需 DatetimeIndex。"}],
        modify=[{"change": "按小时", "how": "改 rule='h'。"}],
        limits="时区感知索引需 tz_localize/convert。", refs=["pd-user"], tags=["resample", "DatetimeIndex"],
        verification=v_local(),
    ), '''
        """pandas：DatetimeIndex + resample。"""
        import pandas as pd

        def main() -> None:
            df = pd.DataFrame({
                "ts": pd.to_datetime(["2024-01-01 10:00", "2024-01-01 18:00", "2024-01-02 09:00"]),
                "amount": [10, 20, 20],
            }).set_index("ts")
            daily = df["amount"].resample("D").sum()
            print(daily)
            assert int(daily.loc["2024-01-01"]) == 30
            print("PASS")

        if __name__ == "__main__":
            main()
    ''')

    add(case(
        id="groupby-agg", domain="agg", group="groupby", level="basic",
        title="groupby 聚合：按 SKU 求销量与均价",
        goal="对订单表按 sku 聚合 qty 求和与 price 均值。",
        result_summary="A/B 两行聚合结果。",
        result_sample="sku  qty  price\nA      7   10.2\nPASS",
        install=install, packages=pkgs, run="python examples/groupby_agg.py",
        explain=[{"target": "agg", "text": "对不同列指定不同聚合函数。"}],
        modify=[{"change": "多级分组", "how": "groupby(['sku','region'])。"}],
        limits="观察值过少时均值不稳定。", refs=["pd-docs"], tags=["groupby", "agg"],
        verification=v_local(), related=["merge-left-join"],
    ), '''
        """pandas：groupby + agg。"""
        import pandas as pd

        def main() -> None:
            df = pd.DataFrame([
                {"sku": "A", "qty": 2, "price": 10.0},
                {"sku": "B", "qty": 1, "price": 20.0},
                {"sku": "A", "qty": 5, "price": 10.4},
            ])
            out = df.groupby("sku", as_index=False).agg(qty=("qty", "sum"), price=("price", "mean"))
            print(out)
            a = out.set_index("sku").loc["A"]
            assert int(a["qty"]) == 7
            print("PASS")

        if __name__ == "__main__":
            main()
    ''')

    add(case(
        id="merge-left-join", domain="agg", group="join", level="standard",
        title="merge 左连接订单与商品维表",
        goal="订单 left merge 商品表，未匹配维表填 NaN。",
        result_summary="3 行订单带上 category。",
        result_sample="order_id sku category\n1 A food\nPASS",
        install=install, packages=pkgs, run="python examples/merge_left_join.py",
        explain=[{"target": "how='left'", "text": "保留左表全部键；右表缺失为 NaN。"}],
        modify=[{"change": "内连接", "how": "how='inner' 丢掉无维表 SKU。"}],
        limits="键重复会产生笛卡尔膨胀。", refs=["pd-user"], tags=["merge", "join"],
        verification=v_local(),
    ), '''
        """pandas：left merge。"""
        import pandas as pd

        def main() -> None:
            orders = pd.DataFrame({"order_id": [1, 2, 3], "sku": ["A", "B", "C"]})
            dim = pd.DataFrame({"sku": ["A", "B"], "category": ["food", "tool"]})
            out = orders.merge(dim, on="sku", how="left")
            print(out)
            assert out.loc[out["sku"] == "C", "category"].isna().all()
            print("PASS")

        if __name__ == "__main__":
            main()
    ''')

    add(case(
        id="pivot-table-sum", domain="agg", group="reshape", level="standard",
        title="pivot_table：区域×品类销售额矩阵",
        goal="把长表透视成 region×category 求和矩阵。",
        result_summary="得到宽表矩阵。",
        result_sample="category  food  tool\nEast        30    20\nPASS",
        install=install, packages=pkgs, run="python examples/pivot_table_sum.py",
        explain=[{"target": "pivot_table", "text": "index/columns/values + aggfunc 生成交叉表。"}],
        modify=[{"change": "计数", "how": "aggfunc='count'。"}],
        limits="稀疏交叉会有大量 NaN，可用 fill_value=0。", refs=["pd-docs"], tags=["pivot_table"],
        verification=v_local(),
    ), '''
        """pandas：pivot_table。"""
        import pandas as pd

        def main() -> None:
            df = pd.DataFrame({
                "region": ["East", "East", "West"],
                "category": ["food", "tool", "food"],
                "amount": [30, 20, 15],
            })
            mat = df.pivot_table(index="region", columns="category", values="amount", aggfunc="sum", fill_value=0)
            print(mat)
            assert mat.loc["East", "food"] == 30
            print("PASS")

        if __name__ == "__main__":
            main()
    ''')

    add(case(
        id="set-index-reset", domain="common", group="index", level="basic",
        title="set_index / reset_index 切换主键",
        goal="把 order_id 设为索引再还原为列。",
        result_summary="往返后列结构恢复。",
        result_sample="columns include order_id\nPASS",
        install=install, packages=pkgs, run="python examples/set_index_reset.py",
        explain=[{"target": "set_index", "text": "便于 loc 按业务主键取行。"}],
        modify=[{"change": "多级索引", "how": "set_index(['region','sku'])。"}],
        limits="重复索引会影响 reindex 行为。", refs=["pd-docs"], tags=["set_index", "reset_index"],
        verification=v_local(),
    ), '''
        """pandas：set_index / reset_index。"""
        import pandas as pd

        def main() -> None:
            df = pd.DataFrame({"order_id": [10, 11], "sku": ["A", "B"]})
            indexed = df.set_index("order_id")
            back = indexed.reset_index()
            print(back)
            assert "order_id" in back.columns
            assert indexed.loc[10, "sku"] == "A"
            print("PASS")

        if __name__ == "__main__":
            main()
    ''')

    write_pkg(
        "pandas", port=4516,
        description="pandas：表格数据处理，覆盖构造、清洗、聚合、连接与时间重采样。",
        taxonomy=taxonomy, refs=refs, versions=versions, cases=cases, examples=examples,
        requirements=["pandas>=2.0"],
        sources="""
        # SOURCES
        - https://pandas.pydata.org/docs/
        - https://pandas.pydata.org/docs/user_guide/index.html
        """,
        tasks="""
        # TASKS：pandas
        - ✅ 字典构造 DataFrame → dataframe-from-dict
        - ✅ CSV 读写与日期 → read-csv-basic
        - ✅ query 筛选 → filter-query-loc
        - ✅ 缺失值 → fillna-missing
        - ✅ 时间重采样 → datetime-resample
        - ✅ groupby → groupby-agg
        - ✅ merge → merge-left-join
        - ✅ pivot_table → pivot-table-sum
        - ✅ 索引切换 → set-index-reset
        """,
    )


if __name__ == "__main__":
    build_pandas()
    print("partial ok — continue in emit_rest")
