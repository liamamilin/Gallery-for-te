#!/usr/bin/env python3
"""HEAVY formal-only: geopandas, pyspark, rasterio — no real e2e."""
from __future__ import annotations

from common import case, dedent, v_analysis, v_formal, write_pkg

TODAY = "2026-12-15"
HEAVY = (
    f"{TODAY} 按任务约束 HEAVY formal-only：未安装重依赖、未做端到端实跑；"
    "案例为完整可执行脚本，验证状态为 formal/analysis。"
)


def build_geopandas():
    install = ["pip install geopandas shapely pyproj"]
    pkgs = ["geopandas", "shapely"]
    note = HEAVY + " Geo 栈依赖系统 GDAL/GEOS，本环境跳过实跑。"
    taxonomy = [
        {"id": "construct", "name": "构造与读写", "description": "GeoDataFrame 与文件。", "color": "amber", "kind": "outcome",
         "groups": [["build", "构造"], ["io", "读写"]]},
        {"id": "geom", "name": "几何运算", "description": "缓冲、裁剪、融合。", "color": "mint", "kind": "outcome",
         "groups": [["buffer", "缓冲"], ["clip", "裁剪"], ["dissolve", "融合"]]},
        {"id": "spatial", "name": "空间关系", "description": "空间连接与投影。", "color": "blue", "kind": "outcome",
         "groups": [["join", "连接"], ["crs", "投影"]]},
        {"id": "common", "name": "通用操作", "description": "绘图。", "color": "rose", "kind": "common",
         "groups": [["plot", "绘图"]]},
    ]
    refs = {
        "gpd": {"title": "GeoPandas", "url": "https://geopandas.org/en/stable/"},
        "shapely": {"title": "Shapely", "url": "https://shapely.readthedocs.io/"},
    }
    versions = {"python": ">=3.10", "as_of": TODAY, "packages": {"geopandas": ">=0.14"}, "notes": "HEAVY formal-only。"}
    cases, examples = [], {}

    def add(c, code):
        cases.append(c); examples[c["id"].replace("-", "_")] = dedent(code)

    add(case(id="points-geodataframe", domain="construct", group="build", level="basic",
             title="用 Point 构造 GeoDataFrame", goal="三点生成 GDF 并检查 CRS 可设置。",
             result_summary="3 个点几何。", result_sample="len=3",
             install=install, packages=pkgs, run="python examples/points_geodataframe.py",
             explain=[{"target": "GeoDataFrame", "text": "带 geometry 列的表格。"}],
             modify=[{"change": "属性列", "how": "增加 name。"}],
             limits="需 shapely。", refs=["gpd"], tags=["GeoDataFrame"],
             verification=v_formal(note)),
        '''
        import geopandas as gpd
        from shapely.geometry import Point
        def main() -> None:
            gdf = gpd.GeoDataFrame({"id": [1, 2, 3]}, geometry=[Point(0, 0), Point(1, 1), Point(2, 0)], crs="EPSG:4326")
            print(gdf); assert len(gdf) == 3 and gdf.crs.to_epsg() == 4326; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="write-read-geojson", domain="construct", group="io", level="basic",
             title="GeoJSON 往返读写", goal="to_file / read_file GeoJSON。",
             result_summary="往返 2 行。", result_sample="2",
             install=install, packages=pkgs, run="python examples/write_read_geojson.py",
             explain=[{"target": "to_file", "text": "按驱动写出矢量。"}],
             modify=[{"change": "GPKG", "how": "driver='GPKG'。"}],
             limits="驱动依赖 Fiona/GDAL。", refs=["gpd"], tags=["GeoJSON"],
             verification=v_formal(note)),
        '''
        from pathlib import Path
        import geopandas as gpd
        from shapely.geometry import Point
        def main() -> None:
            p = Path("_tmp.geojson")
            gdf = gpd.GeoDataFrame({"n": ["a", "b"]}, geometry=[Point(0, 0), Point(1, 1)], crs="EPSG:4326")
            gdf.to_file(p, driver="GeoJSON"); back = gpd.read_file(p); p.unlink(missing_ok=True)
            assert len(back) == 2; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="buffer-polygons", domain="geom", group="buffer", level="basic",
             title="点缓冲生成多边形", goal="对点 buffer 得到 Polygon。",
             result_summary="几何类型 Polygon。", result_sample="Polygon",
             install=install, packages=pkgs, run="python examples/buffer_polygons.py",
             explain=[{"target": "buffer", "text": "按距离膨胀几何。"}],
             modify=[{"change": "距离", "how": "改 buffer(0.5)。"}],
             limits="地理 CRS 距离单位是度。", refs=["gpd", "shapely"], tags=["buffer"],
             verification=v_formal(note)),
        '''
        import geopandas as gpd
        from shapely.geometry import Point
        def main() -> None:
            gdf = gpd.GeoDataFrame(geometry=[Point(0, 0)], crs="EPSG:3857")
            out = gdf.copy(); out["geometry"] = gdf.buffer(10)
            assert out.geom_type.iloc[0] == "Polygon"; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="clip-by-mask", domain="geom", group="clip", level="standard",
             title="clip 用多边形裁剪线", goal="线被矩形 mask 裁剪后仍相交。",
             result_summary="裁剪结果非空。", result_sample="non-empty",
             install=install, packages=pkgs, run="python examples/clip_by_mask.py",
             explain=[{"target": "clip", "text": "保留与 mask 相交部分。"}],
             modify=[{"change": "多边形输入", "how": "换 Polygon 图层。"}],
             limits="CRS 必须一致。", refs=["gpd"], tags=["clip"],
             verification=v_analysis(note)),
        '''
        import geopandas as gpd
        from shapely.geometry import LineString, box
        def main() -> None:
            lines = gpd.GeoDataFrame(geometry=[LineString([(0, 0), (2, 2)])], crs="EPSG:4326")
            mask = gpd.GeoDataFrame(geometry=[box(0.5, 0.5, 1.5, 1.5)], crs="EPSG:4326")
            out = gpd.clip(lines, mask); print(out); assert not out.empty; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="dissolve-regions", domain="geom", group="dissolve", level="standard",
             title="dissolve 按属性融合多边形", goal="同组多边形融合为更少要素。",
             result_summary="组数减少。", result_sample="1 group",
             install=install, packages=pkgs, run="python examples/dissolve_regions.py",
             explain=[{"target": "dissolve", "text": "按列融合几何。"}],
             modify=[{"change": "aggfunc", "how": "聚合数值列。"}],
             limits="无效几何需先修复。", refs=["gpd"], tags=["dissolve"],
             verification=v_formal(note)),
        '''
        import geopandas as gpd
        from shapely.geometry import box
        def main() -> None:
            gdf = gpd.GeoDataFrame({"region": ["E", "E", "W"]}, geometry=[box(0, 0, 1, 1), box(1, 0, 2, 1), box(3, 0, 4, 1)])
            out = gdf.dissolve(by="region"); print(out); assert len(out) == 2; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="spatial-join-intersects", domain="spatial", group="join", level="standard",
             title="sjoin 相交连接点与面", goal="点落入多边形后带上面属性。",
             result_summary="命中属性。", result_sample="zone=A",
             install=install, packages=pkgs, run="python examples/spatial_join_intersects.py",
             explain=[{"target": "sjoin", "text": "基于空间谓词连接。"}],
             modify=[{"change": "within", "how": "predicate='within'。"}],
             limits="大数据需空间索引。", refs=["gpd"], tags=["sjoin"],
             verification=v_formal(note)),
        '''
        import geopandas as gpd
        from shapely.geometry import Point, box
        def main() -> None:
            pts = gpd.GeoDataFrame({"id": [1]}, geometry=[Point(0.5, 0.5)], crs="EPSG:4326")
            polys = gpd.GeoDataFrame({"zone": ["A"]}, geometry=[box(0, 0, 1, 1)], crs="EPSG:4326")
            out = gpd.sjoin(pts, polys, predicate="intersects")
            assert out.iloc[0]["zone"] == "A"; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="to-crs-reproject", domain="spatial", group="crs", level="basic",
             title="to_crs 重投影到 Web Mercator", goal="4326 → 3857 后 CRS 改变。",
             result_summary="EPSG:3857。", result_sample="3857",
             install=install, packages=pkgs, run="python examples/to_crs_reproject.py",
             explain=[{"target": "to_crs", "text": "变换坐标参考系。"}],
             modify=[{"change": "目标", "how": "EPSG:32650。"}],
             limits="跨全球墨卡托变形大。", refs=["gpd"], tags=["to_crs"],
             verification=v_formal(note)),
        '''
        import geopandas as gpd
        from shapely.geometry import Point
        def main() -> None:
            gdf = gpd.GeoDataFrame(geometry=[Point(120, 30)], crs="EPSG:4326")
            out = gdf.to_crs(3857); print(out.crs); assert out.crs.to_epsg() == 3857; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="plot-geodataframe", domain="common", group="plot", level="basic",
             title="GeoDataFrame.plot 导出示意图", goal="plot 后保存到 Axes 图。",
             result_summary="生成图形对象。", result_sample="Axes",
             install=install + ["pip install matplotlib"], packages=pkgs + ["matplotlib"],
             run="python examples/plot_geodataframe.py",
             explain=[{"target": "plot", "text": "基于 matplotlib 的矢量绘图。"}],
             modify=[{"change": "着色", "how": "column='id'。"}],
             limits="需 matplotlib。", refs=["gpd"], tags=["plot"],
             verification=v_analysis(note)),
        '''
        from pathlib import Path
        import matplotlib
        matplotlib.use("Agg")
        import geopandas as gpd
        from shapely.geometry import Point
        def main() -> None:
            gdf = gpd.GeoDataFrame({"id": [1, 2]}, geometry=[Point(0, 0), Point(1, 1)], crs="EPSG:4326")
            ax = gdf.plot(); p = Path("_tmp_gpd.png"); ax.figure.savefig(p); p.unlink(missing_ok=True)
            assert ax is not None; print("PASS")
        if __name__ == "__main__": main()
        ''')

    write_pkg("geopandas", port=4520,
              description="GeoPandas：GeoDataFrame、GeoJSON、缓冲/裁剪/融合、空间连接、投影与绘图（HEAVY formal）。",
              taxonomy=taxonomy, refs=refs, versions=versions, cases=cases, examples=examples,
              requirements=["geopandas>=0.14", "shapely>=2.0", "pyproj>=3.6", "matplotlib>=3.8"],
              sources="# SOURCES\n- https://geopandas.org/en/stable/\n",
              tasks="# TASKS\n- ✅ 8 geopandas cases (formal/analysis)\n",
              heavy_note=note)


def build_pyspark():
    install = ["pip install pyspark", "# 需要本机 Java 运行时"]
    pkgs = ["pyspark"]
    note = HEAVY + " 本机无可用 Java Runtime，PySpark 会话无法端到端启动。"
    taxonomy = [
        {"id": "session", "name": "会话与 DataFrame", "description": "SparkSession 与创建。", "color": "amber", "kind": "outcome",
         "groups": [["start", "启动"], ["create", "创建"]]},
        {"id": "transform", "name": "变换", "description": "select/filter/聚合/窗口。", "color": "mint", "kind": "outcome",
         "groups": [["select", "选择"], ["agg", "聚合"], ["window", "窗口"]]},
        {"id": "join-sql", "name": "连接与 SQL", "description": "join 与临时视图。", "color": "blue", "kind": "outcome",
         "groups": [["join", "连接"], ["sql", "SQL"]]},
        {"id": "common", "name": "通用操作", "description": "写出。", "color": "rose", "kind": "common",
         "groups": [["write", "写出"]]},
    ]
    refs = {
        "spark": {"title": "PySpark", "url": "https://spark.apache.org/docs/latest/api/python/"},
        "sql": {"title": "Spark SQL Guide", "url": "https://spark.apache.org/docs/latest/sql-programming-guide.html"},
    }
    versions = {"python": ">=3.10", "as_of": TODAY, "packages": {"pyspark": ">=3.5"}, "notes": "HEAVY formal-only；需 Java。"}
    cases, examples = [], {}

    def add(c, code):
        cases.append(c); examples[c["id"].replace("-", "_")] = dedent(code)

    add(case(id="spark-session-local", domain="session", group="start", level="basic",
             title="创建 local SparkSession", goal="builder.master('local[1]') 获取 version。",
             result_summary="会话可用。", result_sample="version str",
             install=install, packages=pkgs, run="python examples/spark_session_local.py",
             explain=[{"target": "SparkSession.builder", "text": "入口；local 模式单机。"}],
             modify=[{"change": "appName", "how": "改应用名。"}],
             limits="必须有 Java。", refs=["spark"], tags=["SparkSession"],
             verification=v_formal(note)),
        '''
        from pyspark.sql import SparkSession
        def main() -> None:
            spark = SparkSession.builder.master("local[1]").appName("gallery").getOrCreate()
            print(spark.version); assert spark.version; spark.stop(); print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="create-dataframe-rows", domain="session", group="create", level="basic",
             title="createDataFrame 从行列表", goal="创建两列 DF 并 count。",
             result_summary="2 行。", result_sample="2",
             install=install, packages=pkgs, run="python examples/create_dataframe_rows.py",
             explain=[{"target": "createDataFrame", "text": "从 Python 行构造。"}],
             modify=[{"change": "schema", "how": "显式 StructType。"}],
             limits="大对象序列化成本高。", refs=["spark"], tags=["DataFrame"],
             verification=v_formal(note)),
        '''
        from pyspark.sql import SparkSession
        def main() -> None:
            spark = SparkSession.builder.master("local[1]").appName("gallery").getOrCreate()
            df = spark.createDataFrame([(1, "A"), (2, "B")], ["id", "sku"])
            n = df.count(); spark.stop(); assert n == 2; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="select-filter", domain="transform", group="select", level="basic",
             title="select/filter 筛选列与行", goal="保留 id>1 的 sku。",
             result_summary="1 行 B。", result_sample="B",
             install=install, packages=pkgs, run="python examples/select_filter.py",
             explain=[{"target": "filter", "text": "列表达式过滤。"}],
             modify=[{"change": "where", "how": "等价 where。"}],
             limits="惰性求值至 action。", refs=["spark"], tags=["filter"],
             verification=v_formal(note)),
        '''
        from pyspark.sql import SparkSession
        from pyspark.sql import functions as F
        def main() -> None:
            spark = SparkSession.builder.master("local[1]").appName("gallery").getOrCreate()
            df = spark.createDataFrame([(1, "A"), (2, "B")], ["id", "sku"])
            rows = df.filter(F.col("id") > 1).select("sku").collect()
            spark.stop(); assert rows[0]["sku"] == "B"; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="groupby-agg", domain="transform", group="agg", level="basic",
             title="groupBy 聚合求和", goal="按 sku 求 qty 和。",
             result_summary="A=7。", result_sample="7",
             install=install, packages=pkgs, run="python examples/groupby_agg.py",
             explain=[{"target": "groupBy.agg", "text": "分布式聚合。"}],
             modify=[{"change": "多指标", "how": "avg/max。"}],
             limits="倾斜键需盐化。", refs=["sql"], tags=["groupBy"],
             verification=v_formal(note)),
        '''
        from pyspark.sql import SparkSession
        from pyspark.sql import functions as F
        def main() -> None:
            spark = SparkSession.builder.master("local[1]").appName("gallery").getOrCreate()
            df = spark.createDataFrame([("A", 2), ("B", 1), ("A", 5)], ["sku", "qty"])
            rows = {r["sku"]: r["s"] for r in df.groupBy("sku").agg(F.sum("qty").alias("s")).collect()}
            spark.stop(); assert rows["A"] == 7; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="window-rank", domain="transform", group="window", level="advanced",
             title="Window 按分区排名", goal="对组内 qty 降序 rank。",
             result_summary="最大 qty rank=1。", result_sample="1",
             install=install, packages=pkgs, run="python examples/window_rank.py",
             explain=[{"target": "Window", "text": "分区排序窗口。"}],
             modify=[{"change": "dense_rank", "how": "换函数。"}],
             limits="大窗口耗内存。", refs=["sql"], tags=["Window"],
             verification=v_analysis(note)),
        '''
        from pyspark.sql import SparkSession, Window
        from pyspark.sql import functions as F
        def main() -> None:
            spark = SparkSession.builder.master("local[1]").appName("gallery").getOrCreate()
            df = spark.createDataFrame([("A", 5), ("A", 2), ("B", 9)], ["sku", "qty"])
            w = Window.partitionBy("sku").orderBy(F.col("qty").desc())
            rows = df.withColumn("rk", F.rank().over(w)).filter(F.col("rk") == 1).collect()
            spark.stop(); assert {r["sku"] for r in rows} == {"A", "B"}; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="join-inner", domain="join-sql", group="join", level="standard",
             title="DataFrame 等值 inner join", goal="订单连接维表拿 category。",
             result_summary="命中 food。", result_sample="food",
             install=install, packages=pkgs, run="python examples/join_inner.py",
             explain=[{"target": "join", "text": "按键连接。"}],
             modify=[{"change": "left", "how": "how='left'。"}],
             limits="重复键膨胀。", refs=["sql"], tags=["join"],
             verification=v_formal(note)),
        '''
        from pyspark.sql import SparkSession
        def main() -> None:
            spark = SparkSession.builder.master("local[1]").appName("gallery").getOrCreate()
            o = spark.createDataFrame([(1, "A")], ["id", "sku"])
            d = spark.createDataFrame([("A", "food")], ["sku", "category"])
            cat = o.join(d, on="sku", how="inner").collect()[0]["category"]
            spark.stop(); assert cat == "food"; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="temp-view-sql", domain="join-sql", group="sql", level="standard",
             title="createOrReplaceTempView 跑 SQL", goal="注册临时视图后 SQL 查询。",
             result_summary="COUNT=2。", result_sample="2",
             install=install, packages=pkgs, run="python examples/temp_view_sql.py",
             explain=[{"target": "TempView", "text": "用 SQL 查 DataFrame。"}],
             modify=[{"change": "全局", "how": "createGlobalTempView。"}],
             limits="会话结束视图消失。", refs=["sql"], tags=["SQL"],
             verification=v_formal(note)),
        '''
        from pyspark.sql import SparkSession
        def main() -> None:
            spark = SparkSession.builder.master("local[1]").appName("gallery").getOrCreate()
            spark.createDataFrame([(1,), (2,)], ["id"]).createOrReplaceTempView("t")
            n = spark.sql("SELECT COUNT(*) AS c FROM t").collect()[0]["c"]
            spark.stop(); assert n == 2; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="write-parquet", domain="common", group="write", level="standard",
             title="write.parquet 落盘再读回", goal="写出 parquet 目录并 count。",
             result_summary="读回 2 行。", result_sample="2",
             install=install, packages=pkgs, run="python examples/write_parquet.py",
             explain=[{"target": "write.parquet", "text": "列式落盘。"}],
             modify=[{"change": "分区", "how": "partitionBy('sku')。"}],
             limits="目录输出非单文件。", refs=["spark"], tags=["parquet"],
             verification=v_analysis(note)),
        '''
        import shutil
        from pathlib import Path
        from pyspark.sql import SparkSession
        def main() -> None:
            spark = SparkSession.builder.master("local[1]").appName("gallery").getOrCreate()
            path = Path("_tmp_spark_parquet")
            if path.exists(): shutil.rmtree(path)
            spark.createDataFrame([(1, "A"), (2, "B")], ["id", "sku"]).write.mode("overwrite").parquet(str(path))
            n = spark.read.parquet(str(path)).count(); spark.stop(); shutil.rmtree(path, ignore_errors=True)
            assert n == 2; print("PASS")
        if __name__ == "__main__": main()
        ''')

    write_pkg("pyspark", port=4521,
              description="PySpark：local 会话、DataFrame 变换、窗口、Join/SQL 与 Parquet（HEAVY formal，需 Java）。",
              taxonomy=taxonomy, refs=refs, versions=versions, cases=cases, examples=examples,
              requirements=["pyspark>=3.5"],
              sources="# SOURCES\n- https://spark.apache.org/docs/latest/api/python/\n",
              tasks="# TASKS\n- ✅ 8 pyspark cases (formal/analysis)\n",
              heavy_note=note)


def build_rasterio():
    install = ["pip install rasterio", "# 通常需要 GDAL 系统库"]
    pkgs = ["rasterio"]
    note = HEAVY + " rasterio/GDAL 未在本环境安装；案例完整但仅形式/分析验证。"
    taxonomy = [
        {"id": "io", "name": "打开与写出", "description": "dataset profile 与 GeoTIFF。", "color": "amber", "kind": "outcome",
         "groups": [["open", "打开"], ["write", "写出"]]},
        {"id": "read", "name": "读取窗口", "description": "波段与窗口读。", "color": "mint", "kind": "outcome",
         "groups": [["band", "波段"], ["window", "窗口"]]},
        {"id": "geo", "name": "地理参考", "description": "CRS、变换、重投影。", "color": "blue", "kind": "outcome",
         "groups": [["crs", "CRS"], ["reproject", "重投影"], ["mask", "掩膜"]]},
        {"id": "common", "name": "通用操作", "description": "仿射变换。", "color": "rose", "kind": "common",
         "groups": [["transform", "变换"]]},
    ]
    refs = {
        "rio": {"title": "rasterio", "url": "https://rasterio.readthedocs.io/"},
        "gdal": {"title": "GDAL", "url": "https://gdal.org/"},
    }
    versions = {"python": ">=3.10", "as_of": TODAY, "packages": {"rasterio": ">=1.3"}, "notes": "HEAVY formal-only。"}
    cases, examples = [], {}

    def add(c, code):
        cases.append(c); examples[c["id"].replace("-", "_")] = dedent(code)

    add(case(id="write-geotiff", domain="io", group="write", level="basic",
             title="写出单波段 GeoTIFF", goal="用 profile 写 8×8 uint8 栅格。",
             result_summary="文件生成。", result_sample="exists",
             install=install, packages=pkgs, run="python examples/write_geotiff.py",
             explain=[{"target": "rasterio.open(w)", "text": "按 profile 创建栅格。"}],
             modify=[{"change": "压缩", "how": "compress='lzw'。"}],
             limits="需 GDAL。", refs=["rio"], tags=["GeoTIFF"],
             verification=v_formal(note)),
        '''
        from pathlib import Path
        import numpy as np
        import rasterio
        from rasterio.transform import from_origin
        def main() -> None:
            p = Path("_tmp.tif"); data = np.arange(64, dtype=np.uint8).reshape(8, 8)
            profile = {"driver": "GTiff", "height": 8, "width": 8, "count": 1, "dtype": "uint8",
                       "crs": "EPSG:4326", "transform": from_origin(0, 8, 1, 1)}
            with rasterio.open(p, "w", **profile) as ds: ds.write(data, 1)
            assert p.exists(); p.unlink(); print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="open-profile", domain="io", group="open", level="basic",
             title="打开栅格读取 profile", goal="写后打开检查 width/crs。",
             result_summary="width=8。", result_sample="8",
             install=install, packages=pkgs, run="python examples/open_profile.py",
             explain=[{"target": "profile", "text": "驱动元数据字典。"}],
             modify=[{"change": "tags", "how": "读 tags。"}],
             limits="损坏文件会报错。", refs=["rio"], tags=["profile"],
             verification=v_formal(note)),
        '''
        from pathlib import Path
        import numpy as np
        import rasterio
        from rasterio.transform import from_origin
        def main() -> None:
            p = Path("_tmp_p.tif")
            profile = {"driver": "GTiff", "height": 8, "width": 8, "count": 1, "dtype": "uint8",
                       "crs": "EPSG:4326", "transform": from_origin(0, 8, 1, 1)}
            with rasterio.open(p, "w", **profile) as ds: ds.write(np.zeros((8, 8), np.uint8), 1)
            with rasterio.open(p) as ds:
                assert ds.width == 8 and ds.count == 1
            p.unlink(); print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="read-band", domain="read", group="band", level="basic",
             title="read(1) 读取第一波段数组", goal="读回数组 shape 匹配。",
             result_summary="(8,8)。", result_sample="(8, 8)",
             install=install, packages=pkgs, run="python examples/read_band.py",
             explain=[{"target": "read", "text": "波段号从 1 开始。"}],
             modify=[{"change": "多波段", "how": "read([1,2])。"}],
             limits="大图勿一次全读。", refs=["rio"], tags=["read"],
             verification=v_formal(note)),
        '''
        from pathlib import Path
        import numpy as np
        import rasterio
        from rasterio.transform import from_origin
        def main() -> None:
            p = Path("_tmp_b.tif"); arr = np.ones((8, 8), np.uint8)
            profile = {"driver": "GTiff", "height": 8, "width": 8, "count": 1, "dtype": "uint8",
                       "crs": "EPSG:4326", "transform": from_origin(0, 8, 1, 1)}
            with rasterio.open(p, "w", **profile) as ds: ds.write(arr, 1)
            with rasterio.open(p) as ds: data = ds.read(1)
            p.unlink(); assert data.shape == (8, 8); print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="windowed-read", domain="read", group="window", level="standard",
             title="Window 窗口读取子块", goal="读取左上 2×2 窗口。",
             result_summary="shape (2,2)。", result_sample="(2, 2)",
             install=install, packages=pkgs, run="python examples/windowed_read.py",
             explain=[{"target": "Window", "text": "行列偏移与大小。"}],
             modify=[{"change": "boundless", "how": "boundless=True。"}],
             limits="窗口越界需处理。", refs=["rio"], tags=["Window"],
             verification=v_formal(note)),
        '''
        from pathlib import Path
        import numpy as np
        import rasterio
        from rasterio.windows import Window
        from rasterio.transform import from_origin
        def main() -> None:
            p = Path("_tmp_w.tif"); arr = np.arange(64, dtype=np.uint8).reshape(8, 8)
            profile = {"driver": "GTiff", "height": 8, "width": 8, "count": 1, "dtype": "uint8",
                       "crs": "EPSG:4326", "transform": from_origin(0, 8, 1, 1)}
            with rasterio.open(p, "w", **profile) as ds: ds.write(arr, 1)
            with rasterio.open(p) as ds: block = ds.read(1, window=Window(0, 0, 2, 2))
            p.unlink(); assert block.shape == (2, 2); print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="crs-and-bounds", domain="geo", group="crs", level="basic",
             title="读取 CRS 与 bounds", goal="打开后检查 CRS EPSG 与 bounds。",
             result_summary="EPSG:4326。", result_sample="4326",
             install=install, packages=pkgs, run="python examples/crs_and_bounds.py",
             explain=[{"target": "ds.crs / bounds", "text": "地理参考范围。"}],
             modify=[{"change": "lc", "how": "看 lc。"}],
             limits="无 CRS 时为 None。", refs=["rio"], tags=["crs"],
             verification=v_formal(note)),
        '''
        from pathlib import Path
        import numpy as np
        import rasterio
        from rasterio.transform import from_origin
        def main() -> None:
            p = Path("_tmp_c.tif")
            profile = {"driver": "GTiff", "height": 8, "width": 8, "count": 1, "dtype": "uint8",
                       "crs": "EPSG:4326", "transform": from_origin(10, 20, 1, 1)}
            with rasterio.open(p, "w", **profile) as ds: ds.write(np.zeros((8, 8), np.uint8), 1)
            with rasterio.open(p) as ds:
                assert ds.crs.to_epsg() == 4326 and ds.bounds.left == 10
            p.unlink(); print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="reproject-array", domain="geo", group="reproject", level="advanced",
             title="reproject 数组到新变换", goal="把源数组重投影到目标 transform。",
             result_summary="目标数组写满。", result_sample="dst ok",
             install=install, packages=pkgs, run="python examples/reproject_array.py",
             explain=[{"target": "reproject", "text": "按变换重采样。"}],
             modify=[{"change": "重采样", "how": "Resampling.bilinear。"}],
             limits="CRS 不一致需 dest CRS。", refs=["rio"], tags=["reproject"],
             verification=v_analysis(note)),
        '''
        import numpy as np
        import rasterio
        from rasterio.transform import from_origin
        from rasterio.warp import reproject, Resampling
        def main() -> None:
            src = np.ones((8, 8), np.float32); dst = np.zeros((4, 4), np.float32)
            reproject(source=src, destination=dst,
                      src_transform=from_origin(0, 8, 1, 1), src_crs="EPSG:4326",
                      dst_transform=from_origin(0, 8, 2, 2), dst_crs="EPSG:4326",
                      resampling=Resampling.nearest)
            assert dst.shape == (4, 4) and dst.sum() > 0; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="mask-raster", domain="geo", group="mask", level="advanced",
             title="mask 用几何裁剪栅格", goal="多边形 mask 后得到裁剪数组。",
             result_summary="裁剪数组非空。", result_sample="masked",
             install=install + ["pip install shapely"], packages=pkgs + ["shapely"],
             run="python examples/mask_raster.py",
             explain=[{"target": "mask.mask", "text": "几何裁剪/掩膜。"}],
             modify=[{"change": "crop", "how": "crop=True。"}],
             limits="几何须同 CRS。", refs=["rio"], tags=["mask"],
             verification=v_analysis(note)),
        '''
        from pathlib import Path
        import numpy as np
        import rasterio
        from rasterio.mask import mask
        from rasterio.transform import from_origin
        from shapely.geometry import mapping, box
        def main() -> None:
            p = Path("_tmp_m.tif")
            profile = {"driver": "GTiff", "height": 8, "width": 8, "count": 1, "dtype": "uint8",
                       "crs": "EPSG:4326", "transform": from_origin(0, 8, 1, 1)}
            with rasterio.open(p, "w", **profile) as ds: ds.write(np.full((8, 8), 5, np.uint8), 1)
            with rasterio.open(p) as ds:
                out, _ = mask(ds, [mapping(box(1, 1, 3, 3))], crop=True)
            p.unlink(); assert out.size > 0; print("PASS")
        if __name__ == "__main__": main()
        ''')
    add(case(id="xy-transform", domain="common", group="transform", level="standard",
             title="xy / index 像素与坐标互转", goal="用 transform 把行列转到坐标再转回。",
             result_summary="往返行列一致。", result_sample="PASS",
             install=install, packages=pkgs, run="python examples/xy_transform.py",
             explain=[{"target": "xy / index", "text": "仿射变换互转。"}],
             modify=[{"change": "中心", "how": "offset='center'。"}],
             limits="旋转栅格更复杂。", refs=["rio"], tags=["transform"],
             verification=v_formal(note)),
        '''
        import rasterio
        from rasterio.transform import from_origin
        def main() -> None:
            transform = from_origin(100, 200, 10, 10)
            x, y = rasterio.transform.xy(transform, 0, 0, offset="ul")
            r, c = rasterio.transform.rowcol(transform, x, y)
            assert (r, c) == (0, 0); print("PASS")
        if __name__ == "__main__": main()
        ''')

    write_pkg("rasterio", port=4531,
              description="rasterio：GeoTIFF 读写、窗口、CRS、重投影、掩膜与坐标变换（HEAVY formal）。",
              taxonomy=taxonomy, refs=refs, versions=versions, cases=cases, examples=examples,
              requirements=["rasterio>=1.3", "numpy>=1.26", "shapely>=2.0"],
              sources="# SOURCES\n- https://rasterio.readthedocs.io/\n",
              tasks="# TASKS\n- ✅ 8 rasterio cases (formal/analysis)\n",
              heavy_note=note)


if __name__ == "__main__":
    build_geopandas(); build_pyspark(); build_rasterio()
