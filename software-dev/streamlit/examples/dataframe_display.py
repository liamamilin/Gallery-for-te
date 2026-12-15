"""st.dataframe：展示 pandas 表格。

用法：
  python examples/dataframe_display.py          # AppTest 无头验证
  streamlit run examples/dataframe_display.py   # 浏览器查看
"""
from __future__ import annotations


def build() -> None:
    import pandas as pd
    import streamlit as st

    df = pd.DataFrame({"城市": ["北京", "上海"], "销量": [120, 95]})
    st.title("销售表")
    st.dataframe(df, width="stretch")


def main() -> None:
    try:
        from streamlit.runtime.scriptrunner import get_script_run_ctx

        if get_script_run_ctx() is not None:
            build()
            return
    except Exception:
        pass

    from streamlit.testing.v1 import AppTest

    at = AppTest.from_function(build)
    at.run()
    assert not at.exception
    assert at.title[0].value == "销售表"
    assert len(at.dataframe) >= 1
    print("rows", len(at.dataframe[0].value))

    print("PASS")


if __name__ == "__main__":
    main()
