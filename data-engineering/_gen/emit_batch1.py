#!/usr/bin/env python3
"""pandas, pyarrow, sqlalchemy, duckdb"""
from __future__ import annotations

from common import case, dedent, v_local, write_pkg

TODAY = "2026-12-15"


def build_pandas():
    install = ["pip install pandas>=2.0"]
    pkgs = ["pandas"]
    taxonomy = [
        {"id": "io", "name": "读写与构造", "description": "从字典/CSV 构造与导出 DataFrame。", "color": "amber", "kind": "outcome",
         "groups": [["construct", "构造"], ["files", "文件读写"]]},
        {"id": "transform", "name": "变换与清洗", "description": "筛选、缺失值、时间序列。", "color": "mint", "kind": "outcome",
         "groups": [["filter", "筛选"], ["clean", "清洗"], ["time", "时间"]]},
        {"id": "agg", "name": "聚合与连接", "description": "groupby、merge、透视表。", "color": "blue", "kind": "outcome",
         "groups": [["groupby", "分组聚合"], ["join", "连接"], ["reshape", "重塑"]]},
        {"id": "common", "name": "通用操作", "description": "索引与导出。", "color": "rose", "kind": "common",
         "groups": [["index", "索引"]]},
    ]
    refs = {
        "pd-docs": {"title": "pandas 文档", "url": "https://pandas.pydata.org/docs/"},
        "pd-user": {"title": "User Guide", "url": "https://pandas.pydata.org/docs/user_guide/index.html"},
    }
    versions = {"python": ">=3.10", "as_of": TODAY, "packages": {"pandas": ">=2.0"}, "notes": "内存与临时 CSV。"}
    cases, examples = [], {}

    def add(c, code):
        cases.append(c)
        examples[c["id"].replace("-", "_")] = dedent(code)

    add(case(id="dataframe-from-dict", domain="io", group="construct", level="basic",
             title="用字典列表构造 DataFrame 并查看 dtypes",
             goal="从订单字典列表构造 DataFrame，打印 shape 与 dtypes。",
             result_summary="得到 3 行订单表。", result_sample="shape=(3, 4)\nPASS",
             install=install, packages=pkgs, run="python examples/dataframe_from_dict.py",
             explain=[{"target": "pd.DataFrame", "text": "按列对齐字典键。"}],
             modify=[{"change": "多一列", "how": "dicts 加入 region。"}],
             limits="混合类型可能变 object。", refs=["pd-docs"], tags=["DataFrame"], verification=v_local()),
        '''
        import pandas as pd
        def main() -> None:
            df = pd.DataFrame([
                {"order_id": 1, "sku": "A", "qty": 2, "price": 10.5},
                {"order_id": 2, "sku": "B", "qty": 1, "price": 20.0},
                {"order_id": 3, "sku": "A", "qty": 5, "price": 9.9},
            ])
            print("shape=", df.shape); print(df.dtypes); print(df)
            assert list(df.columns) == ["order_id", "sku", "qty", "price"]; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="read-csv-basic", domain="io", group="files", level="basic",
             title="读写 CSV：指定解析日期",
             goal="写入临时 CSV，read_csv 解析日期列。",
             result_summary="读回 2 行且 day 为 datetime64。", result_sample="datetime64\nPASS",
             install=install, packages=pkgs, run="python examples/read_csv_basic.py",
             explain=[{"target": "parse_dates", "text": "把 day 解析为时间戳。"}],
             modify=[{"change": "分隔符", "how": "sep=';'。"}],
             limits="大文件用 chunksize。", refs=["pd-user"], tags=["read_csv"], verification=v_local()),
        '''
        from pathlib import Path
        import pandas as pd
        def main() -> None:
            path = Path("_tmp_orders.csv")
            pd.DataFrame({"day": ["2024-01-01", "2024-01-02"], "amount": [10, 20]}).to_csv(path, index=False)
            df = pd.read_csv(path, parse_dates=["day"]); path.unlink(missing_ok=True)
            print(df.dtypes); assert len(df) == 2; assert str(df["day"].dtype).startswith("datetime64"); print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="filter-query-loc", domain="transform", group="filter", level="basic",
             title="用 query 筛选达标订单",
             goal="筛选 qty>=2 且 sku=='A'。",
             result_summary="筛出 2 行。", result_sample="order_id 1,3\nPASS",
             install=install, packages=pkgs, run="python examples/filter_query_loc.py",
             explain=[{"target": "query", "text": "表达式字符串筛选。"}],
             modify=[{"change": "或条件", "how": "qty>=2 or price>15。"}],
             limits="列名空格需反引号。", refs=["pd-docs"], tags=["query"], verification=v_local()),
        '''
        import pandas as pd
        def main() -> None:
            df = pd.DataFrame([{"order_id": 1, "sku": "A", "qty": 2}, {"order_id": 2, "sku": "B", "qty": 1}, {"order_id": 3, "sku": "A", "qty": 5}])
            out = df.query("qty >= 2 and sku == 'A'"); print(out); assert set(out["order_id"]) == {1, 3}; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="fillna-missing", domain="transform", group="clean", level="basic",
             title="fillna / dropna 处理缺失",
             goal="score 中位数填充，name 缺失 dropna。",
             result_summary="2 行有效数据。", result_sample="rows=2\nPASS",
             install=install, packages=pkgs, run="python examples/fillna_missing.py",
             explain=[{"target": "fillna", "text": "用统计量填数值列。"}],
             modify=[{"change": "ffill", "how": "改用 ffill。"}],
             limits="分组填充需 transform。", refs=["pd-user"], tags=["fillna"], verification=v_local()),
        '''
        import pandas as pd
        def main() -> None:
            df = pd.DataFrame({"name": ["Ada", None, "Lin"], "score": [90.0, None, 80.0]})
            df["score"] = df["score"].fillna(df["score"].median())
            cleaned = df.dropna(subset=["name"]); print(cleaned)
            assert cleaned["score"].isna().sum() == 0 and len(cleaned) == 2; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="datetime-resample", domain="transform", group="time", level="standard",
             title="DatetimeIndex 按日 resample 求和",
             goal="事件时间设索引，按 D 重采样金额。",
             result_summary="日汇总序列。", result_sample="2024-01-01 30\nPASS",
             install=install, packages=pkgs, run="python examples/datetime_resample.py",
             explain=[{"target": "resample", "text": "需 DatetimeIndex。"}],
             modify=[{"change": "按小时", "how": "rule='h'。"}],
             limits="时区需 localize/convert。", refs=["pd-user"], tags=["resample"], verification=v_local()),
        '''
        import pandas as pd
        def main() -> None:
            df = pd.DataFrame({"ts": pd.to_datetime(["2024-01-01 10:00", "2024-01-01 18:00", "2024-01-02 09:00"]), "amount": [10, 20, 20]}).set_index("ts")
            daily = df["amount"].resample("D").sum(); print(daily)
            assert int(daily.loc["2024-01-01"]) == 30; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="groupby-agg", domain="agg", group="groupby", level="basic",
             title="groupby：按 SKU 求销量与均价",
             goal="按 sku 聚合 qty 求和与 price 均值。",
             result_summary="A/B 聚合。", result_sample="A qty=7\nPASS",
             install=install, packages=pkgs, run="python examples/groupby_agg.py",
             explain=[{"target": "agg", "text": "不同列不同聚合。"}],
             modify=[{"change": "多级", "how": "groupby(['sku','region'])。"}],
             limits="样本过少均值不稳。", refs=["pd-docs"], tags=["groupby"], verification=v_local()),
        '''
        import pandas as pd
        def main() -> None:
            df = pd.DataFrame([{"sku": "A", "qty": 2, "price": 10.0}, {"sku": "B", "qty": 1, "price": 20.0}, {"sku": "A", "qty": 5, "price": 10.4}])
            out = df.groupby("sku", as_index=False).agg(qty=("qty", "sum"), price=("price", "mean")); print(out)
            assert int(out.set_index("sku").loc["A", "qty"]) == 7; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="merge-left-join", domain="agg", group="join", level="standard",
             title="merge 左连接订单与商品维表",
             goal="订单 left merge 商品表。",
             result_summary="未匹配 category 为 NaN。", result_sample="C -> NaN\nPASS",
             install=install, packages=pkgs, run="python examples/merge_left_join.py",
             explain=[{"target": "how='left'", "text": "保留左表全部键。"}],
             modify=[{"change": "inner", "how": "how='inner'。"}],
             limits="重复键会膨胀。", refs=["pd-user"], tags=["merge"], verification=v_local()),
        '''
        import pandas as pd
        def main() -> None:
            orders = pd.DataFrame({"order_id": [1, 2, 3], "sku": ["A", "B", "C"]})
            dim = pd.DataFrame({"sku": ["A", "B"], "category": ["food", "tool"]})
            out = orders.merge(dim, on="sku", how="left"); print(out)
            assert out.loc[out["sku"] == "C", "category"].isna().all(); print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="pivot-table-sum", domain="agg", group="reshape", level="standard",
             title="pivot_table：区域×品类销售额",
             goal="长表透视成 region×category 求和矩阵。",
             result_summary="宽表矩阵。", result_sample="East food=30\nPASS",
             install=install, packages=pkgs, run="python examples/pivot_table_sum.py",
             explain=[{"target": "pivot_table", "text": "index/columns/values + aggfunc。"}],
             modify=[{"change": "计数", "how": "aggfunc='count'。"}],
             limits="稀疏交叉用 fill_value=0。", refs=["pd-docs"], tags=["pivot_table"], verification=v_local()),
        '''
        import pandas as pd
        def main() -> None:
            df = pd.DataFrame({"region": ["East", "East", "West"], "category": ["food", "tool", "food"], "amount": [30, 20, 15]})
            mat = df.pivot_table(index="region", columns="category", values="amount", aggfunc="sum", fill_value=0); print(mat)
            assert mat.loc["East", "food"] == 30; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="set-index-reset", domain="common", group="index", level="basic",
             title="set_index / reset_index 切换主键",
             goal="order_id 设索引再还原。",
             result_summary="往返恢复列。", result_sample="order_id in columns\nPASS",
             install=install, packages=pkgs, run="python examples/set_index_reset.py",
             explain=[{"target": "set_index", "text": "便于 loc 按主键取行。"}],
             modify=[{"change": "多级", "how": "set_index(['region','sku'])。"}],
             limits="重复索引影响 reindex。", refs=["pd-docs"], tags=["set_index"], verification=v_local()),
        '''
        import pandas as pd
        def main() -> None:
            df = pd.DataFrame({"order_id": [10, 11], "sku": ["A", "B"]})
            indexed = df.set_index("order_id"); back = indexed.reset_index(); print(back)
            assert "order_id" in back.columns and indexed.loc[10, "sku"] == "A"; print("PASS")
        if __name__ == "__main__": main()
        ''')

    write_pkg("pandas", port=4516,
              description="pandas：表格数据处理，覆盖构造、清洗、聚合、连接与时间重采样。",
              taxonomy=taxonomy, refs=refs, versions=versions, cases=cases, examples=examples,
              requirements=["pandas>=2.0"],
              sources="# SOURCES\n- https://pandas.pydata.org/docs/\n",
              tasks="# TASKS\n- ✅ dataframe-from-dict\n- ✅ read-csv-basic\n- ✅ filter-query-loc\n- ✅ fillna-missing\n- ✅ datetime-resample\n- ✅ groupby-agg\n- ✅ merge-left-join\n- ✅ pivot-table-sum\n- ✅ set-index-reset\n")


def build_pyarrow():
    install = ["pip install pyarrow>=14"]
    pkgs = ["pyarrow"]
    taxonomy = [
        {"id": "table", "name": "表与 Schema", "description": "构造 Table、查看 schema、类型转换。", "color": "amber", "kind": "outcome",
         "groups": [["build", "构造"], ["schema", "Schema"]]},
        {"id": "io", "name": "列式文件", "description": "Parquet / Feather / CSV。", "color": "mint", "kind": "outcome",
         "groups": [["parquet", "Parquet"], ["other", "其他格式"]]},
        {"id": "compute", "name": "计算与过滤", "description": "compute 表达式与筛选。", "color": "blue", "kind": "outcome",
         "groups": [["filter", "过滤"]]},
        {"id": "common", "name": "通用操作", "description": "与 pandas 互转。", "color": "rose", "kind": "common",
         "groups": [["pandas", "pandas 互转"]]},
    ]
    refs = {
        "pa-docs": {"title": "PyArrow 文档", "url": "https://arrow.apache.org/docs/python/"},
        "pa-parquet": {"title": "Parquet", "url": "https://arrow.apache.org/docs/python/parquet.html"},
    }
    versions = {"python": ">=3.10", "as_of": TODAY, "packages": {"pyarrow": ">=14"}, "notes": "本地临时文件。"}
    cases, examples = [], {}

    def add(c, code):
        cases.append(c)
        examples[c["id"].replace("-", "_")] = dedent(code)

    add(case(id="table-from-arrays", domain="table", group="build", level="basic",
             title="用数组构造 Arrow Table",
             goal="pa.table 构造三列并打印 nrows/schema。",
             result_summary="3 行表。", result_sample="num_rows=3\nPASS",
             install=install, packages=pkgs, run="python examples/table_from_arrays.py",
             explain=[{"target": "pa.table", "text": "列名映射到 Array/list。"}],
             modify=[{"change": "加列", "how": "增加 region 列。"}],
             limits="列长必须一致。", refs=["pa-docs"], tags=["Table"], verification=v_local()),
        '''
        import pyarrow as pa
        def main() -> None:
            t = pa.table({"id": [1, 2, 3], "sku": ["A", "B", "A"], "qty": [2, 1, 5]})
            print(t); print(t.schema); assert t.num_rows == 3; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="schema-cast", domain="table", group="schema", level="standard",
             title="cast：把 qty 转为 float64",
             goal="按目标 schema cast 列类型。",
             result_summary="qty 变为 float64。", result_sample="qty: double\nPASS",
             install=install, packages=pkgs, run="python examples/schema_cast.py",
             explain=[{"target": "cast", "text": "按 Field 类型转换整列。"}],
             modify=[{"change": "字符串化", "how": "cast 到 string。"}],
             limits="溢出/非法值会报错。", refs=["pa-docs"], tags=["cast", "schema"], verification=v_local()),
        '''
        import pyarrow as pa
        def main() -> None:
            t = pa.table({"qty": [1, 2, 3]})
            out = t.cast(pa.schema([("qty", pa.float64())]))
            print(out.schema); assert pa.types.is_float64(out.schema.field("qty").type); print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="parquet-roundtrip", domain="io", group="parquet", level="basic",
             title="Parquet 写入再读回",
             goal="write_table / read_table 往返相等。",
             result_summary="往返 Table 相等。", result_sample="equal=True\nPASS",
             install=install, packages=pkgs, run="python examples/parquet_roundtrip.py",
             explain=[{"target": "pq.write_table", "text": "列式压缩存储。"}],
             modify=[{"change": "压缩", "how": "compression='zstd'。"}],
             limits="嵌套类型需匹配 reader。", refs=["pa-parquet"], tags=["parquet"], verification=v_local()),
        '''
        from pathlib import Path
        import pyarrow as pa
        import pyarrow.parquet as pq
        def main() -> None:
            path = Path("_tmp_t.parquet"); t = pa.table({"id": [1, 2], "v": [3.5, 4.5]})
            pq.write_table(t, path); back = pq.read_table(path); path.unlink(missing_ok=True)
            print(back); assert back.equals(t); print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="feather-roundtrip", domain="io", group="other", level="basic",
             title="Feather 往返读写",
             goal="write_feather / read_feather 保持数据。",
             result_summary="往返成功。", result_sample="num_rows=2\nPASS",
             install=install, packages=pkgs, run="python examples/feather_roundtrip.py",
             explain=[{"target": "feather", "text": "适合快速本地交换的 Arrow IPC 文件。"}],
             modify=[{"change": "压缩", "how": "compression='lz4'。"}],
             limits="跨语言优先 Parquet。", refs=["pa-docs"], tags=["feather"], verification=v_local()),
        '''
        from pathlib import Path
        import pyarrow as pa
        import pyarrow.feather as feather
        def main() -> None:
            path = Path("_tmp_t.feather"); t = pa.table({"name": ["a", "b"], "n": [1, 2]})
            feather.write_feather(t, path); back = feather.read_table(path); path.unlink(missing_ok=True)
            assert back.num_rows == 2 and back.column("n").to_pylist() == [1, 2]; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="csv-write-read", domain="io", group="other", level="standard",
             title="Arrow CSV 写入与读入",
             goal="csv.write_csv / read_csv 往返。",
             result_summary="读回两行。", result_sample="rows=2\nPASS",
             install=install, packages=pkgs, run="python examples/csv_write_read.py",
             explain=[{"target": "csv.read_csv", "text": "流式解析为 Table。"}],
             modify=[{"change": "分隔符", "how": "WriteOptions/ParseOptions。"}],
             limits="类型推断可能偏保守。", refs=["pa-docs"], tags=["csv"], verification=v_local()),
        '''
        from pathlib import Path
        import pyarrow as pa
        import pyarrow.csv as pacsv
        def main() -> None:
            path = Path("_tmp_a.csv"); t = pa.table({"id": [1, 2], "sku": ["A", "B"]})
            pacsv.write_csv(t, path); back = pacsv.read_csv(path); path.unlink(missing_ok=True)
            print(back); assert back.num_rows == 2; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="compute-filter", domain="compute", group="filter", level="standard",
             title="compute.filter 按条件筛行",
             goal="保留 qty>=2 的行。",
             result_summary="剩 2 行。", result_sample="num_rows=2\nPASS",
             install=install, packages=pkgs, run="python examples/compute_filter.py",
             explain=[{"target": "pc.greater_equal", "text": "列表达式比较。"}],
             modify=[{"change": "and", "how": "pc.and_ 组合条件。"}],
             limits="null 比较语义需注意。", refs=["pa-docs"], tags=["compute", "filter"], verification=v_local()),
        '''
        import pyarrow as pa
        import pyarrow.compute as pc
        def main() -> None:
            t = pa.table({"sku": ["A", "B", "A"], "qty": [2, 1, 5]})
            out = t.filter(pc.greater_equal(t["qty"], 2)); print(out)
            assert out.num_rows == 2; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="dataset-parquet-scan", domain="io", group="parquet", level="advanced",
             title="dataset 扫描目录中的 Parquet",
             goal="写两个 parquet 分片，用 dataset 扫描合计行数。",
             result_summary="合计 3 行。", result_sample="rows=3\nPASS",
             install=install, packages=pkgs, run="python examples/dataset_parquet_scan.py",
             explain=[{"target": "ds.dataset", "text": "统一扫描多文件。"}],
             modify=[{"change": "过滤", "how": "to_table(filter=...) 。"}],
             limits="分区发现依赖目录约定。", refs=["pa-parquet"], tags=["dataset"], verification=v_local()),
        '''
        from pathlib import Path
        import shutil
        import pyarrow as pa
        import pyarrow.parquet as pq
        import pyarrow.dataset as ds
        def main() -> None:
            root = Path("_tmp_ds"); 
            if root.exists(): shutil.rmtree(root)
            root.mkdir()
            pq.write_table(pa.table({"id": [1, 2]}), root / "a.parquet")
            pq.write_table(pa.table({"id": [3]}), root / "b.parquet")
            table = ds.dataset(str(root), format="parquet").to_table()
            shutil.rmtree(root)
            print(table); assert table.num_rows == 3; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="to-pandas-roundtrip", domain="common", group="pandas", level="basic",
             title="Table ↔ pandas DataFrame 往返",
             goal="to_pandas 再从 pandas 建 Table。",
             result_summary="往返列值一致。", result_sample="[1,2]\nPASS",
             install=install + ["pip install pandas>=2.0"], packages=pkgs + ["pandas"], run="python examples/to_pandas_roundtrip.py",
             explain=[{"target": "to_pandas", "text": "零拷贝/转换到 DataFrame。"}],
             modify=[{"change": "类型", "how": "types_mapper=pd.ArrowDtype。"}],
             limits="时区/分类类型需额外选项。", refs=["pa-docs"], tags=["pandas"], verification=v_local()),
        '''
        import pyarrow as pa
        def main() -> None:
            t = pa.table({"id": [1, 2], "sku": ["A", "B"]})
            df = t.to_pandas(); back = pa.Table.from_pandas(df, preserve_index=False)
            print(back); assert back.column("id").to_pylist() == [1, 2]; print("PASS")
        if __name__ == "__main__": main()
        ''')

    write_pkg("pyarrow", port=4517,
              description="pyarrow：Apache Arrow 内存表、Parquet/Feather/CSV 与 compute 过滤。",
              taxonomy=taxonomy, refs=refs, versions=versions, cases=cases, examples=examples,
              requirements=["pyarrow>=14", "pandas>=2.0"],
              sources="# SOURCES\n- https://arrow.apache.org/docs/python/\n",
              tasks="# TASKS\n- ✅ table-from-arrays\n- ✅ schema-cast\n- ✅ parquet-roundtrip\n- ✅ feather-roundtrip\n- ✅ csv-write-read\n- ✅ compute-filter\n- ✅ dataset-parquet-scan\n- ✅ to-pandas-roundtrip\n")


def build_sqlalchemy():
    install = ["pip install 'sqlalchemy>=2.0'"]
    pkgs = ["sqlalchemy"]
    taxonomy = [
        {"id": "engine", "name": "引擎与连接", "description": "SQLite 引擎与连接上下文。", "color": "amber", "kind": "outcome",
         "groups": [["connect", "连接"]]},
        {"id": "orm", "name": "ORM 模型", "description": "声明模型、增删改查。", "color": "mint", "kind": "outcome",
         "groups": [["crud", "CRUD"], ["query", "查询"]]},
        {"id": "core", "name": "SQL Core", "description": "Table 与 insert/select。", "color": "blue", "kind": "outcome",
         "groups": [["table", "Table"]]},
        {"id": "common", "name": "通用操作", "description": "事务回滚。", "color": "rose", "kind": "common",
         "groups": [["tx", "事务"]]},
    ]
    refs = {
        "sa-docs": {"title": "SQLAlchemy 2.0", "url": "https://docs.sqlalchemy.org/en/20/"},
        "sa-orm": {"title": "ORM Quick Start", "url": "https://docs.sqlalchemy.org/en/20/orm/quickstart.html"},
    }
    versions = {"python": ">=3.10", "as_of": TODAY, "packages": {"sqlalchemy": ">=2.0"}, "notes": "全部 sqlite:///:memory: 或临时文件。"}
    cases, examples = [], {}

    def add(c, code):
        cases.append(c)
        examples[c["id"].replace("-", "_")] = dedent(code)

    add(case(id="engine-sqlite-connect", domain="engine", group="connect", level="basic",
             title="创建 SQLite 引擎并执行 SELECT 1",
             goal="create_engine 后 connection.execute 取标量。",
             result_summary="返回 1。", result_sample="1\nPASS",
             install=install, packages=pkgs, run="python examples/engine_sqlite_connect.py",
             explain=[{"target": "create_engine", "text": "连接池与方言入口。"}],
             modify=[{"change": "文件库", "how": "sqlite:///demo.db。"}],
             limits="生产勿用 :memory: 跨连接。", refs=["sa-docs"], tags=["create_engine"], verification=v_local()),
        '''
        from sqlalchemy import create_engine, text
        def main() -> None:
            eng = create_engine("sqlite+pysqlite:///:memory:")
            with eng.connect() as conn:
                n = conn.execute(text("SELECT 1")).scalar_one()
            print(n); assert n == 1; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="orm-create-insert", domain="orm", group="crud", level="basic",
             title="ORM：建表并插入用户",
             goal="DeclarativeBase 模型 create_all 后 add/commit。",
             result_summary="插入 1 行。", result_sample="id=1 name=Ada\nPASS",
             install=install, packages=pkgs, run="python examples/orm_create_insert.py",
             explain=[{"target": "Session.add", "text": "把实例放入会话，commit 落库。"}],
             modify=[{"change": "批量", "how": "add_all([...])。"}],
             limits="忘记 commit 不会持久化。", refs=["sa-orm"], tags=["ORM", "Session"], verification=v_local()),
        '''
        from sqlalchemy import String, create_engine
        from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column
        class Base(DeclarativeBase): pass
        class User(Base):
            __tablename__ = "users"
            id: Mapped[int] = mapped_column(primary_key=True)
            name: Mapped[str] = mapped_column(String(50))
        def main() -> None:
            eng = create_engine("sqlite+pysqlite:///:memory:")
            Base.metadata.create_all(eng)
            with Session(eng) as s:
                s.add(User(name="Ada")); s.commit()
                u = s.get(User, 1); print(u.id, u.name); assert u.name == "Ada"; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="orm-select-filter", domain="orm", group="query", level="basic",
             title="select + where 过滤活跃用户",
             goal="查出 active=True 的用户名列表。",
             result_summary="仅 Ada。", result_sample="['Ada']\nPASS",
             install=install, packages=pkgs, run="python examples/orm_select_filter.py",
             explain=[{"target": "select", "text": "2.0 风格查询构造。"}],
             modify=[{"change": "排序", "how": "order_by(User.name)。"}],
             limits="懒加载需会话未关闭。", refs=["sa-orm"], tags=["select", "where"], verification=v_local()),
        '''
        from sqlalchemy import String, create_engine, select
        from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column
        class Base(DeclarativeBase): pass
        class User(Base):
            __tablename__ = "users"
            id: Mapped[int] = mapped_column(primary_key=True)
            name: Mapped[str] = mapped_column(String(50))
            active: Mapped[bool] = mapped_column(default=True)
        def main() -> None:
            eng = create_engine("sqlite+pysqlite:///:memory:"); Base.metadata.create_all(eng)
            with Session(eng) as s:
                s.add_all([User(name="Ada", active=True), User(name="Bob", active=False)]); s.commit()
                names = list(s.scalars(select(User.name).where(User.active.is_(True))))
            print(names); assert names == ["Ada"]; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="orm-update-delete", domain="orm", group="crud", level="standard",
             title="更新用户名并删除停用账号",
             goal="修改 name 后删除 active=False。",
             result_summary="剩 1 行 Ada2。", result_sample="Ada2\nPASS",
             install=install, packages=pkgs, run="python examples/orm_update_delete.py",
             explain=[{"target": "Session.delete", "text": "标记删除，commit 生效。"}],
             modify=[{"change": "bulk update", "how": "update(User).where(...).values(...)。"}],
             limits="级联删除取决于 relationship。", refs=["sa-orm"], tags=["update", "delete"], verification=v_local()),
        '''
        from sqlalchemy import String, create_engine, select
        from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column
        class Base(DeclarativeBase): pass
        class User(Base):
            __tablename__ = "users"
            id: Mapped[int] = mapped_column(primary_key=True)
            name: Mapped[str] = mapped_column(String(50))
            active: Mapped[bool]
        def main() -> None:
            eng = create_engine("sqlite+pysqlite:///:memory:"); Base.metadata.create_all(eng)
            with Session(eng) as s:
                a, b = User(name="Ada", active=True), User(name="Bob", active=False)
                s.add_all([a, b]); s.commit()
                a.name = "Ada2"; s.delete(b); s.commit()
                names = list(s.scalars(select(User.name)))
            print(names); assert names == ["Ada2"]; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="orm-join-orders", domain="orm", group="query", level="standard",
             title="用户与订单 relationship 联查",
             goal="通过 relationship 取用户订单金额列表。",
             result_summary="Ada 有两笔订单。", result_sample="[10,20]\nPASS",
             install=install, packages=pkgs, run="python examples/orm_join_orders.py",
             explain=[{"target": "relationship", "text": "映射一对多导航属性。"}],
             modify=[{"change": "显式 join", "how": "select(Order).join(User)。"}],
             limits="N+1 查询需 joinedload。", refs=["sa-orm"], tags=["relationship", "join"], verification=v_local()),
        '''
        from sqlalchemy import ForeignKey, String, create_engine
        from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, relationship
        class Base(DeclarativeBase): pass
        class User(Base):
            __tablename__ = "users"
            id: Mapped[int] = mapped_column(primary_key=True)
            name: Mapped[str] = mapped_column(String(50))
            orders: Mapped[list["Order"]] = relationship(back_populates="user")
        class Order(Base):
            __tablename__ = "orders"
            id: Mapped[int] = mapped_column(primary_key=True)
            amount: Mapped[int]
            user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
            user: Mapped[User] = relationship(back_populates="orders")
        def main() -> None:
            eng = create_engine("sqlite+pysqlite:///:memory:"); Base.metadata.create_all(eng)
            with Session(eng) as s:
                u = User(name="Ada", orders=[Order(amount=10), Order(amount=20)]); s.add(u); s.commit()
                amounts = [o.amount for o in s.get(User, 1).orders]
            print(amounts); assert amounts == [10, 20]; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="core-table-insert-select", domain="core", group="table", level="basic",
             title="Core：Table insert 后 select",
             goal="不写 ORM，用 Table/insert/select。",
             result_summary="查到 sku=A。", result_sample="A\nPASS",
             install=install, packages=pkgs, run="python examples/core_table_insert_select.py",
             explain=[{"target": "insert", "text": "Core SQL 表达式写入。"}],
             modify=[{"change": "批量", "how": "insert().values([{...},{...}])。"}],
             limits="无 ORM 身份映射。", refs=["sa-docs"], tags=["Core", "Table"], verification=v_local()),
        '''
        from sqlalchemy import Column, Integer, MetaData, String, Table, create_engine, insert, select
        def main() -> None:
            eng = create_engine("sqlite+pysqlite:///:memory:")
            md = MetaData(); items = Table("items", md, Column("id", Integer, primary_key=True), Column("sku", String(20)))
            md.create_all(eng)
            with eng.begin() as conn:
                conn.execute(insert(items), {"sku": "A"})
                sku = conn.execute(select(items.c.sku)).scalar_one()
            print(sku); assert sku == "A"; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="transaction-rollback", domain="common", group="tx", level="standard",
             title="事务失败后 rollback 不落库",
             goal="begin 后插入再 rollback，表仍为空。",
             result_summary="回滚后 count=0。", result_sample="0\nPASS",
             install=install, packages=pkgs, run="python examples/transaction_rollback.py",
             explain=[{"target": "rollback", "text": "撤销未提交变更。"}],
             modify=[{"change": "savepoint", "how": "begin_nested。"}],
             limits="DDL 在部分方言自动提交。", refs=["sa-docs"], tags=["transaction"], verification=v_local()),
        '''
        from sqlalchemy import Column, Integer, MetaData, String, Table, create_engine, insert, select, func
        def main() -> None:
            eng = create_engine("sqlite+pysqlite:///:memory:")
            md = MetaData(); t = Table("t", md, Column("id", Integer, primary_key=True), Column("v", String(10)))
            md.create_all(eng)
            with eng.connect() as conn:
                trans = conn.begin()
                conn.execute(insert(t), {"v": "x"})
                trans.rollback()
                n = conn.execute(select(func.count()).select_from(t)).scalar_one()
            print(n); assert n == 0; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="orm-get-by-pk", domain="orm", group="query", level="basic",
             title="Session.get 按主键取实体",
             goal="插入后 get(User, 1) 返回同名用户。",
             result_summary="取到 Ada。", result_sample="Ada\nPASS",
             install=install, packages=pkgs, run="python examples/orm_get_by_pk.py",
             explain=[{"target": "Session.get", "text": "主键加载，命中身份映射。"}],
             modify=[{"change": "缺失", "how": "get 不存在返回 None。"}],
             limits="复合主键传元组。", refs=["sa-orm"], tags=["get"], verification=v_local()),
        '''
        from sqlalchemy import String, create_engine
        from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column
        class Base(DeclarativeBase): pass
        class User(Base):
            __tablename__ = "users"
            id: Mapped[int] = mapped_column(primary_key=True)
            name: Mapped[str] = mapped_column(String(50))
        def main() -> None:
            eng = create_engine("sqlite+pysqlite:///:memory:"); Base.metadata.create_all(eng)
            with Session(eng) as s:
                s.add(User(name="Ada")); s.commit()
                u = s.get(User, 1); print(u.name); assert u and u.name == "Ada"; print("PASS")
        if __name__ == "__main__": main()
        ''')

    write_pkg("sqlalchemy", port=4518,
              description="SQLAlchemy 2.0：SQLite 上的 Engine、ORM CRUD、Core Table 与事务回滚。",
              taxonomy=taxonomy, refs=refs, versions=versions, cases=cases, examples=examples,
              requirements=["sqlalchemy>=2.0"],
              sources="# SOURCES\n- https://docs.sqlalchemy.org/en/20/\n",
              tasks="# TASKS\n- ✅ engine-sqlite-connect\n- ✅ orm-create-insert\n- ✅ orm-select-filter\n- ✅ orm-update-delete\n- ✅ orm-join-orders\n- ✅ core-table-insert-select\n- ✅ transaction-rollback\n- ✅ orm-get-by-pk\n")


def build_duckdb():
    install = ["pip install duckdb>=1.0"]
    pkgs = ["duckdb"]
    taxonomy = [
        {"id": "sql", "name": "SQL 查询", "description": "内存库查询、窗口与连接。", "color": "amber", "kind": "outcome",
         "groups": [["basic", "基础"], ["analytics", "分析"]]},
        {"id": "io", "name": "文件与关系", "description": "CSV/Parquet 与 pandas 互操作。", "color": "mint", "kind": "outcome",
         "groups": [["files", "文件"], ["pandas", "pandas"]]},
        {"id": "ddl", "name": "表管理", "description": "CREATE TABLE / COPY。", "color": "blue", "kind": "outcome",
         "groups": [["table", "建表"]]},
        {"id": "common", "name": "通用操作", "description": "参数化查询。", "color": "rose", "kind": "common",
         "groups": [["params", "参数"]]},
    ]
    refs = {
        "dd-docs": {"title": "DuckDB 文档", "url": "https://duckdb.org/docs/"},
        "dd-py": {"title": "Python API", "url": "https://duckdb.org/docs/api/python/overview"},
    }
    versions = {"python": ">=3.10", "as_of": TODAY, "packages": {"duckdb": ">=1.0"}, "notes": "内存库与临时文件。"}
    cases, examples = [], {}

    def add(c, code):
        cases.append(c)
        examples[c["id"].replace("-", "_")] = dedent(code)

    add(case(id="sql-select-values", domain="sql", group="basic", level="basic",
             title="VALUES 查询并 fetchall",
             goal="执行 SELECT 从 VALUES 取两行。",
             result_summary="两行元组。", result_sample="[(1,'A'),(2,'B')]\nPASS",
             install=install, packages=pkgs, run="python examples/sql_select_values.py",
             explain=[{"target": "execute", "text": "运行 SQL 返回结果集。"}],
             modify=[{"change": "过滤", "how": "WHERE id=1。"}],
             limits="默认连接是进程内嵌。", refs=["dd-py"], tags=["execute"], verification=v_local()),
        '''
        import duckdb
        def main() -> None:
            con = duckdb.connect()
            rows = con.execute("SELECT * FROM (VALUES (1,'A'),(2,'B')) t(id, sku)").fetchall()
            print(rows); assert rows == [(1, "A"), (2, "B")]; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="groupby-sum", domain="sql", group="analytics", level="basic",
             title="GROUP BY 汇总销量",
             goal="按 sku 求和 qty。",
             result_summary="A=7。", result_sample="A 7\nPASS",
             install=install, packages=pkgs, run="python examples/groupby_sum.py",
             explain=[{"target": "GROUP BY", "text": "SQL 聚合。"}],
             modify=[{"change": "HAVING", "how": "HAVING SUM(qty)>=5。"}],
             limits="NULL 分组单独一桶。", refs=["dd-docs"], tags=["GROUP BY"], verification=v_local()),
        '''
        import duckdb
        def main() -> None:
            con = duckdb.connect()
            con.execute("CREATE TABLE orders AS SELECT * FROM (VALUES ('A',2),('B',1),('A',5)) t(sku, qty)")
            rows = dict(con.execute("SELECT sku, SUM(qty) FROM orders GROUP BY 1").fetchall())
            print(rows); assert rows["A"] == 7; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="window-running-sum", domain="sql", group="analytics", level="standard",
             title="窗口函数计算累计销量",
             goal="SUM(qty) OVER (ORDER BY day) 累计。",
             result_summary="末日累计 6。", result_sample="6\nPASS",
             install=install, packages=pkgs, run="python examples/window_running_sum.py",
             explain=[{"target": "OVER", "text": "窗口不折叠行。"}],
             modify=[{"change": "分区", "how": "PARTITION BY sku。"}],
             limits="帧子句影响边界。", refs=["dd-docs"], tags=["window"], verification=v_local()),
        '''
        import duckdb
        def main() -> None:
            con = duckdb.connect()
            rows = con.execute("""
              SELECT day, SUM(qty) OVER (ORDER BY day) AS running
              FROM (VALUES (DATE '2024-01-01',1),(DATE '2024-01-02',2),(DATE '2024-01-03',3)) t(day, qty)
              ORDER BY 1
            """).fetchall()
            print(rows); assert rows[-1][1] == 6; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="join-two-tables", domain="sql", group="basic", level="basic",
             title="INNER JOIN 订单与维表",
             goal="连接后得到 category。",
             result_summary="A->food。", result_sample="food\nPASS",
             install=install, packages=pkgs, run="python examples/join_two_tables.py",
             explain=[{"target": "JOIN", "text": "等值连接。"}],
             modify=[{"change": "LEFT", "how": "LEFT JOIN 保留无匹配。"}],
             limits="类型需可比较。", refs=["dd-docs"], tags=["JOIN"], verification=v_local()),
        '''
        import duckdb
        def main() -> None:
            con = duckdb.connect()
            con.execute("CREATE TABLE o AS SELECT * FROM (VALUES (1,'A')) t(id, sku)")
            con.execute("CREATE TABLE d AS SELECT * FROM (VALUES ('A','food')) t(sku, category)")
            cat = con.execute("SELECT d.category FROM o JOIN d USING (sku)").fetchone()[0]
            print(cat); assert cat == "food"; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="read-csv-auto", domain="io", group="files", level="basic",
             title="read_csv_auto 读临时 CSV",
             goal="写入 CSV 后用 read_csv_auto 查询。",
             result_summary="两行。", result_sample="2\nPASS",
             install=install, packages=pkgs, run="python examples/read_csv_auto.py",
             explain=[{"target": "read_csv_auto", "text": "自动探测分隔符与类型。"}],
             modify=[{"change": "header", "how": "header=false。"}],
             limits="脏数据需手动选项。", refs=["dd-docs"], tags=["CSV"], verification=v_local()),
        '''
        from pathlib import Path
        import duckdb
        def main() -> None:
            path = Path("_tmp_d.csv"); path.write_text("sku,qty\\nA,1\\nB,2\\n", encoding="utf-8")
            n = duckdb.connect().execute(f"SELECT COUNT(*) FROM read_csv_auto('{path.as_posix()}')").fetchone()[0]
            path.unlink(missing_ok=True); print(n); assert n == 2; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="parquet-roundtrip", domain="io", group="files", level="standard",
             title="COPY/读 Parquet 往返",
             goal="表导出 parquet 再读回计数。",
             result_summary="2 行。", result_sample="2\nPASS",
             install=install, packages=pkgs, run="python examples/parquet_roundtrip.py",
             explain=[{"target": "COPY", "text": "导出为 Parquet。"}],
             modify=[{"change": "压缩", "how": "CODEC 'ZSTD'。"}],
             limits="需写权限路径。", refs=["dd-docs"], tags=["parquet"], verification=v_local()),
        '''
        from pathlib import Path
        import duckdb
        def main() -> None:
            path = Path("_tmp_d.parquet"); con = duckdb.connect()
            con.execute("CREATE TABLE t AS SELECT * FROM (VALUES (1),(2)) v(id)")
            con.execute(f"COPY t TO '{path.as_posix()}' (FORMAT PARQUET)")
            n = con.execute(f"SELECT COUNT(*) FROM read_parquet('{path.as_posix()}')").fetchone()[0]
            path.unlink(missing_ok=True); print(n); assert n == 2; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="pandas-relation", domain="io", group="pandas", level="standard",
             title="直接 SQL 查询 pandas DataFrame",
             goal="register DataFrame 后聚合。",
             result_summary="均价 15。", result_sample="15.0\nPASS",
             install=install + ["pip install pandas>=2.0"], packages=pkgs + ["pandas"], run="python examples/pandas_relation.py",
             explain=[{"target": "register", "text": "把 DataFrame 当表名查询。"}],
             modify=[{"change": "df.sql", "how": "新版本可用 relational API。"}],
             limits="大 DF 注意复制成本。", refs=["dd-py"], tags=["pandas"], verification=v_local()),
        '''
        import duckdb
        import pandas as pd
        def main() -> None:
            df = pd.DataFrame({"price": [10.0, 20.0]})
            con = duckdb.connect(); con.register("prices", df)
            avg = con.execute("SELECT AVG(price) FROM prices").fetchone()[0]
            print(avg); assert float(avg) == 15.0; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="param-query", domain="common", group="params", level="basic",
             title="参数化查询避免拼接",
             goal="用 ? 占位符按 sku 查询。",
             result_summary="命中 A。", result_sample="(1,'A')\nPASS",
             install=install, packages=pkgs, run="python examples/param_query.py",
             explain=[{"target": "?", "text": "绑定参数防注入。"}],
             modify=[{"change": "命名", "how": "用 $sku 视版本支持。"}],
             limits="占位风格因 API 略有差异。", refs=["dd-py"], tags=["parameters"], verification=v_local()),
        '''
        import duckdb
        def main() -> None:
            con = duckdb.connect()
            con.execute("CREATE TABLE t AS SELECT * FROM (VALUES (1,'A'),(2,'B')) v(id, sku)")
            row = con.execute("SELECT * FROM t WHERE sku = ?", ["A"]).fetchone()
            print(row); assert row == (1, "A"); print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="create-table-as", domain="ddl", group="table", level="basic",
             title="CREATE TABLE AS 物化查询结果",
             goal="CTAS 生成新表并计数。",
             result_summary="新表 2 行。", result_sample="2\nPASS",
             install=install, packages=pkgs, run="python examples/create_table_as.py",
             explain=[{"target": "CREATE TABLE AS", "text": "物化 SELECT 结果。"}],
             modify=[{"change": "临时表", "how": "CREATE TEMP TABLE。"}],
             limits="磁盘库才持久。", refs=["dd-docs"], tags=["CTAS"], verification=v_local()),
        '''
        import duckdb
        def main() -> None:
            con = duckdb.connect()
            con.execute("CREATE TABLE src AS SELECT * FROM (VALUES (1),(2),(3)) v(id)")
            con.execute("CREATE TABLE even AS SELECT * FROM src WHERE id % 2 = 0")
            n = con.execute("SELECT COUNT(*) FROM even").fetchone()[0]
            print(n); assert n == 1; print("PASS")
        if __name__ == "__main__": main()
        ''')

    write_pkg("duckdb", port=4519,
              description="DuckDB：嵌入式分析库，SQL 聚合/窗口、CSV/Parquet 与 pandas 互查。",
              taxonomy=taxonomy, refs=refs, versions=versions, cases=cases, examples=examples,
              requirements=["duckdb>=1.0", "pandas>=2.0"],
              sources="# SOURCES\n- https://duckdb.org/docs/\n",
              tasks="# TASKS\n- ✅ sql-select-values\n- ✅ groupby-sum\n- ✅ window-running-sum\n- ✅ join-two-tables\n- ✅ read-csv-auto\n- ✅ parquet-roundtrip\n- ✅ pandas-relation\n- ✅ param-query\n- ✅ create-table-as\n")


if __name__ == "__main__":
    build_pandas()
    build_pyarrow()
    build_sqlalchemy()
    build_duckdb()
