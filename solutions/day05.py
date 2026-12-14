from solve import Solve
import re

class Day05(Solve):
    day = 5
    title = "Rhythmic Factory"

    @property
    def data(self) -> str:
        return self.load_input("inputs/d05_input.txt")

    def __init__(self, *args, **kwargs): 
        self.test = "[9] [*9] [/2] [1->9] [oct] [bksp]"

    def solve_a(self, data: str) -> int:
        return sum(self.collect_reachable(data, max_presses=3))

    def solve_b(self, data: str, max_val: int = 9999) -> int:
        return sum(self.collect_reachable(data, max_val=max_val))

    def test_a(self) -> None:
        assert self.solve_a(self.test) == 4268

    def test_b(self) -> None:
        assert self.solve_b(self.test) == 35332647

    def parse_button(self, token: str):
        """Parse a single button interior"""
        if token == "oct":
            return lambda x: int(oct(x)[2:])
        if token == "bksp":
            return lambda x: x // 10
        if "->" in token:
            src, dst = token.split("->", 1)
            return lambda x: int(str(x).replace(src, dst))
        if token.startswith("*"):
            factor = int(token[1:])
            return lambda x: x * factor
        if token.startswith("/"):
            divisor = int(token[1:])
            return lambda x: x // divisor

        val = int(token)
        return lambda x: val if x == 0 else int(str(x) + str(val))

    def collect_reachable(
        self,
        data: str,
        max_presses: int | None = None,
        max_val: int | None = None,
    ) -> list[int]:
        tokens = re.findall(r"\[([^\]]+)\]", data)
        buttons = [self.parse_button(tok.strip()) for tok in tokens]

        reachable = {0}
        frontier = {0}
        presses = 0

        while frontier and (max_presses is None or presses < max_presses):
            next_frontier = set()
            for val in frontier:
                for btn in buttons:
                    nxt = btn(val)
                    within_limit = max_val is None or nxt <= max_val
                    if within_limit and nxt not in reachable:
                        reachable.add(nxt)
                        next_frontier.add(nxt)
            frontier = next_frontier
            presses += 1

        return sorted(reachable)
