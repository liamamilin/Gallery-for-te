"""轻量 stateful：计数器状态机。"""
from hypothesis import settings
from hypothesis.stateful import RuleBasedStateMachine, initialize, invariant, rule, run_state_machine_as_test
from hypothesis.strategies import integers


class Counter:
    def __init__(self) -> None:
        self.value = 0

    def add(self, n: int) -> None:
        self.value += n


class CounterMachine(RuleBasedStateMachine):
    def __init__(self) -> None:
        super().__init__()
        self.c = Counter()

    @initialize()
    def init_counter(self) -> None:
        self.c = Counter()

    @rule(n=integers(min_value=-5, max_value=5))
    def add(self, n: int) -> None:
        before = self.c.value
        self.c.add(n)
        assert self.c.value == before + n

    @invariant()
    def value_is_int(self) -> None:
        assert isinstance(self.c.value, int)


def main() -> None:
    Cont = CounterMachine.TestCase
    Cont.settings = settings(max_examples=30, deadline=None, stateful_step_count=20)
    run_state_machine_as_test(CounterMachine, settings=Cont.settings)
    print("stateful ok")
    print("PASS")


if __name__ == "__main__":
    main()
