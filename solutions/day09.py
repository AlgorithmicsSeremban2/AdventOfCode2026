from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import lil_matrix
from collections import deque
from solve import Solve
import numpy as np

class Day09(Solve):
    day = 9
    title = "Peaceful Parlor"

    GRID_TINY  = "F-7\n|#|\nL-J"
    GRID_SMALL = """\n...#..\n......\nF...F.\nL..7..\n......\n...#.."""
    GRID_LARGE = """\n..........\n.|.F..|...\n..|....-..\n...L.F-..J\nL...#...-.\n.....-...|\n..7#L..|..\n|.........\n..||..-.-.\n.........."""

    SHAPES = ("|", "-", "F", "7", "L", "J")
    PORTS: dict[str, frozenset[str]] = {
        "|": frozenset({"U", "D"}),
        "-": frozenset({"L", "R"}),
        "F": frozenset({"D", "R"}),
        "7": frozenset({"D", "L"}),
        "L": frozenset({"U", "R"}),
        "J": frozenset({"U", "L"}),
    }
    PORTS_TO_SHAPE: dict[frozenset[str], str] = {
        ports: shape for shape, ports in PORTS.items()
    }
    DIRS: dict[str, tuple[int, int]] = {
        "U": (-1, 0),
        "D": (1, 0),
        "L": (0, -1),
        "R": (0, 1),
    }
    OPP: dict[str, str] = {
        "U": "D",
        "D": "U",
        "L": "R",
        "R": "L",
    }
    BASE_TIME: dict[str, int] = {
        "|": 2,
        "-": 3,
        "F": 5,
        "7": 7,
        "L": 11,
        "J": 13,
    }

    @property
    def data(self) -> str:
        return self.load_input("inputs/d09_input.txt")

    def __init__(self, *args, **kwargs): 
        pass

    @staticmethod
    def _parse_grid(data: str) -> list[str]:
        rows = [line.strip() for line in data.strip().splitlines() if line.strip()]
        if not rows:
            raise ValueError("Grid is empty")
        width = len(rows[0])
        if any(len(row) != width for row in rows):
            raise ValueError("Grid rows have inconsistent lengths")
        return rows

    @classmethod
    def _score_grid(cls, shapes_grid: list[list[str | None]]) -> int:
        total = 0
        for r, row in enumerate(shapes_grid):
            for c, shape in enumerate(row):
                if shape is not None:
                    total += cls.BASE_TIME[shape] * (1 + r + 1000 * c)
        return total

    def solve_a(self, data: str) -> int:
        rows = self._parse_grid(data)
        h, w = len(rows), len(rows[0])

        shape_to_bit = {ch: 1 << i for i, ch in enumerate(self.SHAPES)}
        has_port_mask = {
            d: sum(
                shape_to_bit[s]
                for s in self.SHAPES
                if d in self.PORTS[s]
            )
            for d in self.DIRS
        }

        all_mask = (1 << len(self.SHAPES)) - 1
        masks = [
            [
                0
                if ch == "#"
                else (shape_to_bit[ch] if ch in self.PORTS else all_mask)
                for ch in row
            ]
            for row in rows
        ]

        queue: deque[tuple[int, int]] = deque(
            (r, c)
            for r in range(h)
            for c in range(w)
            if masks[r][c]
        )
        in_queue = [[bool(masks[r][c]) for c in range(w)] for r in range(h)]

        while queue:
            r, c = queue.popleft()
            in_queue[r][c] = False
            candidates = masks[r][c]
            if not candidates:
                continue

            valid_mask = 0
            for i, shape in enumerate(self.SHAPES):
                bit = 1 << i
                if not (candidates & bit):
                    continue

                ok = True
                for d, (dr, dc) in self.DIRS.items():
                    nr, nc = r + dr, c + dc
                    od = self.OPP[d]
                    in_bounds = 0 <= nr < h and 0 <= nc < w

                    if d in self.PORTS[shape]:
                        if not in_bounds or (masks[nr][nc] & has_port_mask[od]) == 0:
                            ok = False
                            break
                    else:
                        nb = masks[nr][nc] if in_bounds else 0
                        if nb != 0 and (nb & ~has_port_mask[od]) == 0:
                            ok = False
                            break

                if ok:
                    valid_mask |= bit

            if valid_mask != candidates:
                masks[r][c] = valid_mask
                for dr, dc in self.DIRS.values():
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < h and 0 <= nc < w and masks[nr][nc] and not in_queue[nr][nc]:
                        queue.append((nr, nc))
                        in_queue[nr][nc] = True

        resolved: list[list[str | None]] = [[None] * w for _ in range(h)]
        for r in range(h):
            for c in range(w):
                m = masks[r][c]
                if m and (m & (m - 1)) == 0:
                    resolved[r][c] = self.SHAPES[m.bit_length() - 1]

        return self._score_grid(resolved)

    def solve_b(self, data: str) -> int:
        rows = self._parse_grid(data)
        h, w = len(rows), len(rows[0])

        cell_id: dict[tuple[int, int], int] = {}
        id_to_rc: list[tuple[int, int]] = []
        for r in range(h):
            for c in range(w):
                if rows[r][c] != "#":
                    cell_id[(r, c)] = len(id_to_rc)
                    id_to_rc.append((r, c))

        n_cells = len(id_to_rc)
        edges: list[tuple[int, int]] = []
        incident_edges: list[list[tuple[str, int]]] = [[] for _ in range(n_cells)]

        for u, (r, c) in enumerate(id_to_rc):
            for d in ("R", "D"):
                dr, dc = self.DIRS[d]
                nr, nc = r + dr, c + dc
                if (nr, nc) in cell_id:
                    v = cell_id[(nr, nc)]
                    eid = len(edges)
                    edges.append((u, v))
                    incident_edges[u].append((d, eid))
                    incident_edges[v].append((self.OPP[d], eid))

        n_edges = len(edges)
        lb = np.zeros(n_edges, dtype=float)
        ub = np.ones(n_edges, dtype=float)

        for u, (r, c) in enumerate(id_to_rc):
            ch = rows[r][c]
            if ch in self.PORTS:
                req_ports = self.PORTS[ch]
                present_ports = {d for d, _ in incident_edges[u]}
                if not req_ports.issubset(present_ports):
                    raise ValueError(f"Impossible fixed tile at {(r, c)}")
                for d, eid in incident_edges[u]:
                    if d in req_ports:
                        lb[eid] = 1.0
                    else:
                        ub[eid] = 0.0

        constraint_rows: list[list[int]] = []
        constraint_lhs: list[float] = []
        constraint_rhs: list[float] = []

        for u in range(n_cells):
            eids = [eid for _, eid in incident_edges[u]]
            if len(eids) < 2:
                raise ValueError(f"Cell {id_to_rc[u]} has degree < 2")
            constraint_rows.append(eids)
            constraint_lhs.append(2.0)
            constraint_rhs.append(2.0)

        c_obj = np.zeros(n_edges, dtype=float)
        integrality = np.ones(n_edges, dtype=float)
        bounds = Bounds(lb, ub)

        iteration = 0
        while True:
            iteration += 1
            matrix = lil_matrix((len(constraint_rows), n_edges), dtype=float)
            for idx, eids in enumerate(constraint_rows):
                for eid in eids:
                    matrix[idx, eid] = 1.0

            constraints = LinearConstraint(matrix.tocsc(), constraint_lhs, constraint_rhs)
            res = milp(c=c_obj, integrality=integrality, bounds=bounds, constraints=constraints)
            if not res.success:
                raise RuntimeError(f"MILP failed at iteration {iteration}: {res.message}")

            chosen = np.rint(res.x).astype(int)

            adj: list[list[int]] = [[] for _ in range(n_cells)]
            for eid, val in enumerate(chosen):
                if val == 1:
                    u, v = edges[eid]
                    adj[u].append(v)
                    adj[v].append(u)

            visited = [False] * n_cells
            components: list[list[int]] = []
            for start in range(n_cells):
                if not visited[start]:
                    comp = []
                    q = deque([start])
                    visited[start] = True
                    while q:
                        curr = q.popleft()
                        comp.append(curr)
                        for nxt in adj[curr]:
                            if not visited[nxt]:
                                visited[nxt] = True
                                q.append(nxt)
                    components.append(comp)

            if len(components) == 1:
                resolved: list[list[str | None]] = [[None] * w for _ in range(h)]
                for u, (r, c) in enumerate(id_to_rc):
                    used_ports = frozenset(
                        d for d, eid in incident_edges[u] if chosen[eid] == 1
                    )
                    resolved[r][c] = self.PORTS_TO_SHAPE[used_ports]
                return self._score_grid(resolved)

            for comp in components:
                comp_set = set(comp)
                cut_eids = [
                    eid
                    for eid, (u, v) in enumerate(edges)
                    if (u in comp_set) ^ (v in comp_set)
                ]
                constraint_rows.append(cut_eids)
                constraint_lhs.append(2.0)
                constraint_rhs.append(np.inf)

    def test_a(self) -> None:
        assert self.solve_a(self.GRID_TINY)  == 50104
        assert self.solve_a(self.GRID_SMALL) == 290521
        assert self.solve_a(self.GRID_LARGE) == 1853455

    def test_b(self) -> None:
        assert self.solve_b(self.GRID_SMALL) == 662985
        assert self.solve_b(self.GRID_LARGE) == 2663193
