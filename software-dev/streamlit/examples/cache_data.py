"""st.cache_data：缓存昂贵计算，二次命中。

用法：
  python examples/cache_data.py          # AppTest 无头验证
  streamlit run examples/cache_data.py   # 浏览器查看
"""
from __future__ import annotations


def build() -> None:
    import streamlit as st

    st.title("缓存计算")

    @st.cache_data
    def heavy(n: int) -> int:
        return sum(range(n))

    n = st.number_input("n", 1, 1000, 100)
    st.write({"sum": heavy(int(n)), "cache_hits_info": "见终端/缓存"})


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
    assert at.title[0].value == "缓存计算"
    # clear and call via rerun
    at.number_input[0].set_value(10).run()
    assert not at.exception
    print("ok cache_data")

    print("PASS")


if __name__ == "__main__":
    main()
