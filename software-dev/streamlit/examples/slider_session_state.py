"""st.slider + session_state：滑块驱动计数。

用法：
  python examples/slider_session_state.py          # AppTest 无头验证
  streamlit run examples/slider_session_state.py   # 浏览器查看
"""
from __future__ import annotations


def build() -> None:
    import streamlit as st

    st.title("滑块与状态")
    if "factor" not in st.session_state:
        st.session_state.factor = 1
    n = st.slider("倍数", 1, 10, st.session_state.factor)
    st.session_state.factor = n
    st.write(f"结果 = {10 * n}")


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
    assert at.title[0].value == "滑块与状态"
    at.slider[0].set_value(3).run()
    assert not at.exception
    print("factor", at.session_state.factor)
    assert at.session_state.factor == 3
    print("PASS")


if __name__ == "__main__":
    main()
