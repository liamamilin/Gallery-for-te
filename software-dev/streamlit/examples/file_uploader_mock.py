"""st.file_uploader：用 UploadedFile 模拟上传 CSV。

用法：
  python examples/file_uploader_mock.py          # AppTest 无头验证
  streamlit run examples/file_uploader_mock.py   # 浏览器查看
"""
from __future__ import annotations


def build() -> None:
    import pandas as pd
    import streamlit as st

    st.title("文件上传")
    uploaded = st.file_uploader("CSV", type=["csv"])
    if uploaded is not None:
        df = pd.read_csv(uploaded)
        st.dataframe(df)
        st.write(f"行数={len(df)}")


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
    assert at.title[0].value == "文件上传"
    csv = b"a,b\n1,2\n3,4\n"
    at.file_uploader[0].set_value([("demo.csv", csv, "text/csv")]).run()
    assert not at.exception
    print("upload ok")
    print("PASS")


if __name__ == "__main__":
    main()
