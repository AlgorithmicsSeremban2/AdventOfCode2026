from solve import Solve
from math import isqrt

class Day08(Solve):
    day = 8
    title = "Word Pass"

    @property
    def data(self) -> str:
        return self.load_input("inputs/d08_input.txt")

    def __init__(self, *args, **kwargs): 
        self.test = """
            Seed: abcde
            Password start: 60
            Password length: 8
        """

    def solve_a(self, data: str) -> int:
        seed, start, length = self.parse(data)

        # ref, i = seed, 0
        # while len(ref) < start+length:
        #     ref += ref[i:i*2+1][::-1]
        #     i+= 1
        # return ref[start-1:start+length-1]

        return "".join(
            self.char_at(seed, idx)
            for idx in range(start - 1, start - 1 + length)
        )

    def solve_b(self, data: str, k: int = 100000000000000) -> int:
        seed, start, length = self.parse(data)
        return "".join(
            self.char_at(seed, idx)
            for idx in range(k + start - 1, k + start - 1 + length)
        )

    def test_a(self) -> None:
        assert self.solve_a(self.test) == "dceacbed"

    def test_b(self) -> None:
        assert self.solve_b(self.test) == "edebcaac"

    def parse(self, data: str):
        fields = {
            k.strip(): v.strip()
            for line in data.strip().splitlines()
            if ":" in line
            for k, v in [line.strip().split(":", maxsplit=1)]
        }

        return fields["Seed"], int(fields["Password start"]), int(fields["Password length"])

    def char_at(self, seed: str, idx: int) -> str:
        # Well you could apply memoization to make it even faster
        n0 = len(seed)
        while idx >= n0:
            d = idx - n0
            i = (isqrt(1 + 8 * d) - 1) // 2

            chunk_start = n0 + i * (i + 1) // 2
            pos = idx - chunk_start
            next_idx = 2 * i - pos
            if next_idx >= idx:
                next_idx = idx - 1
            idx = next_idx

        return seed[idx]
