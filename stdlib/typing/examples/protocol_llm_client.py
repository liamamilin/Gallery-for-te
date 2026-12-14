"""Protocol：结构性约束 LLM 客户端，无需继承。"""
from typing import Protocol, runtime_checkable


@runtime_checkable
class LLMClient(Protocol):
    def complete(self, prompt: str) -> str: ...


class EchoClient:
    def complete(self, prompt: str) -> str:
        return f"echo:{prompt}"


def run_prompt(client: LLMClient, prompt: str) -> str:
    return client.complete(prompt)


def main() -> None:
    client = EchoClient()
    assert isinstance(client, LLMClient)
    out = run_prompt(client, "hi")
    print(out)
    assert out == "echo:hi"
    print("PASS")


if __name__ == "__main__":
    main()
