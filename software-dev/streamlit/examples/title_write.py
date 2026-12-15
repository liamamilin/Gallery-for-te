"""st.title / st.write：页面标题与正文。

用法：
  python examples/title_write.py          # AppTest 无头验证
  streamlit run examples/title_write.py   # 浏览器查看
"""
from __future__ import annotations


def build() -> None:
    import streamlit as st

    st.title("演示标题")
    st.write("你好，Streamlit")
    st.write({"status": "ok"})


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
    assert at.title[0].value == "演示标题"
    print(at.title[0].value)

    print("PASS")


if __name__ == "__main__":
    main()
