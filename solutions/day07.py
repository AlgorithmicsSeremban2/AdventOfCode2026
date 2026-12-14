from solve import Solve
import numpy as np
import re

class Day07(Solve):
    day = 7
    title = "Lava Flows"

    @property
    def data(self) -> str:
        return self.load_input("inputs/d07_input.txt")

    def __init__(self, *args, **kwargs): 
        self.test = """
            A is at 10606,13707
            B is +17,-161 from A
            C is -91,+60 from D
            E is at 10379,13888
            G is +0,-0 from H
            SHOVEL is between F and C
            F is at 9960,13817
            D is between E and B
        """.strip()

    def solve_a(self, data: str) -> int:
        return self.parse_location(data).get("SHOVEL")
 

    def solve_b(self, data: str) -> int:
        return self.parse_location(data).get("X") 

    def test_a(self) -> None:
        assert self.solve_a(self.test) == (10185, 13797)

    def test_b(self) -> None:
        pass

    def parse_location(self, data: str) -> dict[str, tuple[float, float]]:
        AT_RE = re.compile(r"^(\S+)\s+is\s+at\s+(-?\d+)\s*,\s*(-?\d+)$")
        FROM_RE = re.compile(r"^(\S+)\s+is\s+([+-]\d+)\s*,\s*([+-]\d+)\s+from\s+(\S+)$")
        BETWEEN_RE = re.compile(r"^(\S+)\s+is\s+between\s+(\S+)\s+and\s+(\S+)$")

        lines = [line.strip() for line in data.splitlines() if line.strip()]
        
        nodes = set()
        for line in lines:
            if m := AT_RE.match(line):
                nodes.add(m.group(1))
            elif m := FROM_RE.match(line):
                nodes.add(m.group(1))
                nodes.add(m.group(4))
            elif m := BETWEEN_RE.match(line):
                nodes.add(m.group(1))
                nodes.add(m.group(2))
                nodes.add(m.group(3))

        node_list = list(nodes)
        idx = {name: i for i, name in enumerate(node_list)}
        n = len(node_list)
        rows_A, Bx, By = [], [], []

        for line in lines:
            if m := AT_RE.match(line):
                name, x, y = m.groups()
                row = [0.0] * n
                row[idx[name]] = 1.0
                rows_A.append(row)
                Bx.append(float(x))
                By.append(float(y))

            elif m := FROM_RE.match(line):
                target, dx, dy, ref = m.groups()
                # target - ref = (dx, dy)
                row = [0.0] * n
                row[idx[target]] = 1.0
                row[idx[ref]] = -1.0
                rows_A.append(row)
                Bx.append(float(dx))
                By.append(float(dy))

            elif m := BETWEEN_RE.match(line):
                target, p1, p2 = m.groups()
                # target - 0.5 * p1 - 0.5 * p2 = (0, 0)
                row = [0.0] * n
                row[idx[target]] = 1.0
                row[idx[p1]] -= 0.5
                row[idx[p2]] -= 0.5
                rows_A.append(row)
                Bx.append(0.0)
                By.append(0.0)

        A = np.array(rows_A)
        Bx = np.array(Bx)
        By = np.array(By)

        sol_x, _, _, _ = np.linalg.lstsq(A, Bx, rcond=None)
        sol_y, _, _, _ = np.linalg.lstsq(A, By, rcond=None)

        coords = {}
        for name, i in idx.items():
            coords[name] = (round(sol_x[i], 4), round(sol_y[i], 4))

        return coords
