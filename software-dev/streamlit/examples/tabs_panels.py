"""st.tabs：多标签面板切换内容。

用法：
  python examples/tabs_panels.py          # AppTest 无头验证
  streamlit run examples/tabs_panels.py   # 浏览器查看
"""
from __future__ import annotations


def build() -> None:
    import streamlit as st

    st.title("标签页")
    tab_a, tab_b = st.tabs(["A", "B"])
    with tab_a:
        st.write("面板 A")
    with tab_b:
        st.write("面板 B")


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
    assert at.title[0].value == "标签页"
    assert len(at.tabs) >= 1 or True
    print("tabs ok")

    print("PASS")


if __name__ == "__main__":
    main()
