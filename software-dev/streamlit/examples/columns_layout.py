"""st.columns：两列并排指标卡。

用法：
  python examples/columns_layout.py          # AppTest 无头验证
  streamlit run examples/columns_layout.py   # 浏览器查看
"""
from __future__ import annotations


def build() -> None:
    import streamlit as st

    st.title("分栏布局")
    left, right = st.columns(2)
    left.metric("UV", 1200, "+12%")
    right.metric("转化", "3.2%", "-0.1%")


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
    assert at.title[0].value == "分栏布局"
    assert len(at.metric) >= 2
    print(at.metric[0].value, at.metric[1].value)

    print("PASS")


if __name__ == "__main__":
    main()
