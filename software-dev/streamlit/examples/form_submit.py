"""st.form：表单提交后显示结果。

用法：
  python examples/form_submit.py          # AppTest 无头验证
  streamlit run examples/form_submit.py   # 浏览器查看
"""
from __future__ import annotations


def build() -> None:
    import streamlit as st

    st.title("表单提交")
    with st.form("profile"):
        name = st.text_input("姓名", "Ada")
        score = st.number_input("分数", 0, 100, 88)
        submitted = st.form_submit_button("提交")
    if submitted:
        st.success(f"{name}: {score}")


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
    assert at.title[0].value == "表单提交"
    at.text_input[0].set_value("Lin")
    at.number_input[0].set_value(90)
    at.button[0].click().run()
    assert not at.exception
    assert any("Lin" in str(s.value) for s in at.success)
    print(at.success[0].value)
    print("PASS")


if __name__ == "__main__":
    main()
