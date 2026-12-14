from solve import Solve

class Day00(Solve):
    day = 0
    title = "Template"

    @property
    def data(self) -> str:
        return self.load_input("inputs/d0_input.txt")

    def __init__(self, *args, **kwargs): 
        pass

    def solve_a(self, data: str) -> int:
        return 

    def solve_b(self, data: str) -> int:
        return 

    def test_a(self) -> None:
        pass

    def test_b(self) -> None:
        pass