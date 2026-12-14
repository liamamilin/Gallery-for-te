"""LLM 输出格式不合格时重试：JSON 解析失败 / 缺字段 → 重试并把错误反馈给下一次提示。

FakeLLM 是本地模拟：前两次返回坏输出，第三次返回合法 JSON。tenacity 逻辑是真实的。
"""

import json

from tenacity import RetryCallState, Retrying, retry_if_exception_type, stop_after_attempt


class OutputInvalid(Exception):
    pass


class FakeLLM:
    OUTPUTS = [
        "好的，这是结果：{name: 张三}",  # 不是合法 JSON
        '{"name": "张三"}',  # 缺 age
        '{"name": "张三", "age": 30}',  # 合法
    ]

    def __init__(self):
        self.prompts: list[str] = []

    def complete(self, prompt: str) -> str:
        self.prompts.append(prompt)
        return self.OUTPUTS[len(self.prompts) - 1]


def parse_person(text: str) -> dict:
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise OutputInvalid(f"不是合法 JSON: {exc.msg}") from exc
    missing = {"name", "age"} - data.keys()
    if missing:
        raise OutputInvalid(f"缺少字段: {sorted(missing)}")
    return data


def main() -> None:
    llm = FakeLLM()
    base_prompt = "抽取人物信息，返回 JSON，字段 name, age。"
    feedback = ""

    for attempt in Retrying(
        retry=retry_if_exception_type(OutputInvalid),
        stop=stop_after_attempt(4),
        wait=lambda rs: 0,
        reraise=True,
    ):
        with attempt:
            prompt = base_prompt + (f"\n上次错误：{feedback}" if feedback else "")
            raw = llm.complete(prompt)
            try:
                person = parse_person(raw)
            except OutputInvalid as exc:
                feedback = str(exc)  # 下一次尝试带上错误信息
                print(f"  第 {attempt.retry_state.attempt_number} 次失败: {feedback}")
                raise
    print("最终结果:", person)
    print("调用次数:", len(llm.prompts))
    print("第 3 次提示末行:", llm.prompts[2].splitlines()[-1])
    assert person == {"name": "张三", "age": 30} and len(llm.prompts) == 3
    assert "缺少字段" in llm.prompts[2]
    print("PASS")


if __name__ == "__main__":
    main()
