"""指数退避：用自定义 sleep 记录每次等待时长，不真正睡眠，结果确定。"""

from tenacity import retry, stop_after_attempt, wait_exponential

slept: list[float] = []


def fake_sleep(seconds: float) -> None:
    slept.append(seconds)


attempts = {"n": 0}


@retry(
    stop=stop_after_attempt(6),
    wait=wait_exponential(multiplier=0.5, min=0, max=3),
    sleep=fake_sleep,  # 注入：只记录，不真睡
)
def unstable() -> str:
    attempts["n"] += 1
    if attempts["n"] < 6:
        raise TimeoutError(f"第 {attempts['n']} 次超时")
    return "第 6 次成功"


def main() -> None:
    print(unstable())
    print("各次重试前的等待秒数:", slept)
    # multiplier * 2**(n-1): 0.5, 1, 2, 然后被 max=3 截断为 3, 3
    assert slept == [0.5, 1.0, 2.0, 3.0, 3.0], slept
    print("PASS")


if __name__ == "__main__":
    main()
