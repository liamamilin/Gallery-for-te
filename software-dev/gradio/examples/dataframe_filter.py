"""gr.Dataframe：按阈值过滤表格。"""
from __future__ import annotations

import gradio as gr
import pandas as pd


def filter_rows(df: pd.DataFrame, city: str) -> pd.DataFrame:
    if df is None or df.empty:
        return pd.DataFrame(columns=["城市", "销量"])
    if not city:
        return df
    return df[df["城市"] == city].reset_index(drop=True)


def main() -> None:
    base = pd.DataFrame({"城市": ["北京", "上海", "北京"], "销量": [10, 20, 15]})
    with gr.Blocks() as demo:
        table = gr.Dataframe(value=base, interactive=True)
        city = gr.Textbox(label="城市", value="北京")
        out = gr.Dataframe()
        city.change(filter_rows, inputs=[table, city], outputs=out)

    got = filter_rows(base, "北京")
    assert len(got) == 2
    print(got.to_dict(orient="records"))
    print("PASS")


if __name__ == "__main__":
    main()
