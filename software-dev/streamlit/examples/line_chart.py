"""st.line_chart：折线图展示时间序列。

用法：
  python examples/line_chart.py          # AppTest 无头验证
  streamlit run examples/line_chart.py   # 浏览器查看
"""
from __future__ import annotations


def build() -> None:
    import pandas as pd
    import streamlit as st

    st.title("折线图")
    df = pd.DataFrame({"day": [1, 2, 3, 4], "value": [3, 5, 4, 8]}).set_index("day")
    st.line_chart(df)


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
    assert at.title[0].value == "折线图"
    assert not at.exception
    print("chart ok")

    print("PASS")


if __name__ == "__main__":
    main()
