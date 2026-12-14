from collections import Counter
from solve import Solve

class Day02(Solve):
    day = 2
    title = "Fulminating Farmland"

    @property
    def data(self) -> str:
        return self.load_input("inputs/d02_input.txt")

    def solve_a(self, data: str, start="r", pattern = "roygbv") -> int:
        return self.solve_a2(data, start=start, pattern=pattern)

    def solve_b(self, data: str, start="r", pattern = "roygbv") -> int:
        ref, res, k = Counter(data), 0, len(pattern)
        while ref:
            if start in ref:
                res += ref.pop(start)*k
            for i in range(k-1, 0, -1):
                if pattern[i] in ref:
                    start = pattern[i]
                    pattern = pattern[i:] + pattern[:i]
                    res += i; ref[start] -= 1
                    if ref[start] < 1: del ref[start]
                    break
        return res 

    def test_a(self) -> None:
        assert self.solve_a("roygbv") == 11, "Failed Test 1"
        assert self.solve_a("vbgyor") == 30, "Failed Test 2"
        assert self.solve_a("vvvvvv") == 35, "Failed Test 3"

    def test_b(self) -> None:
        assert self.solve_b("vrvbvg") == 33, "Failed Test 1"
        assert self.solve_b("groovyyoyo") == 55, "Failed Test 2"
        assert self.solve_b("roygbvroygbvroygbv") == 103, "Failed Test 3"

    def solve_a1(self, data, start="r", pattern = "roygbv"):
        res, l = 0, len(pattern)
        for c in data:
            res += ((i:=pattern.index(c)) or l)
            pattern = pattern[i:] + pattern[:i]
        return res

    def solve_a2(self, data, start="r", pattern="roygbv"):
        k = len(pattern)
        pattern = pattern[pattern.index(start):] + pattern[:pattern.index(start)]
        pos = {c: i for i, c in enumerate(pattern)}
        return sum((pos[b] - pos[a]) % k or k for a, b in zip(start + data, data))
