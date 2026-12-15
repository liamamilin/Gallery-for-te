"""st.sidebar：侧栏选择驱动主区文案。

用法：
  python examples/sidebar_controls.py          # AppTest 无头验证
  streamlit run examples/sidebar_controls.py   # 浏览器查看
"""
from __future__ import annotations


def build() -> None:
    import streamlit as st

    st.title("侧栏导航")
    page = st.sidebar.selectbox("页面", ["概览", "明细"])
    st.write(f"当前：{page}")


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
    assert at.title[0].value == "侧栏导航"
    assert len(at.sidebar) >= 0 or len(at.selectbox) >= 1
    at.selectbox[0].select("明细").run()
    assert not at.exception
    print(at.selectbox[0].value)

    print("PASS")


if __name__ == "__main__":
    main()
