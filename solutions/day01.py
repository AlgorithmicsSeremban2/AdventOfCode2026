
from collections import Counter
from solve import Solve
from math import prod

class Day01(Solve):
    day = 1
    title = "Dusty Shed"

    @property
    def data(self) -> str:
        return self.load_input("inputs/d01_input.txt")

    def __init__(self, *args, **kwargs):
        self.test = self.load_input("inputs/d01_test.txt")
        self.f = lambda x: Counter(map(int,x.splitlines())).most_common()

    def solve_a(self, data: str) -> int:
        return prod(v for v,c in self.f(data)[:3])

    def solve_b(self, data: str) -> int:
        return prod(v for v,c in self.f(data)[-3:])

    def test_a(self) -> None:
        assert self.solve_a(self.test) == 186276, "Test 1 should equal 186276"

    def test_b(self) -> None:
        assert self.solve_b(self.test) == 193050, "Test 1 should equal 193050"