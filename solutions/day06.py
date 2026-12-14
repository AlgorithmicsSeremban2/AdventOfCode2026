from collections import deque, defaultdict
from solve import Solve
import numpy as np
import re

class Day06(Solve):
    day = 6
    title = "Obscured Airfield"

    @property
    def data(self) -> str:
        return self.load_input("inputs/d06_input.txt")

    def __init__(self, *args, **kwargs): 
        self.test = """
            7-8
            6-9,8
            1-4,6
            5-7,6,2
            9-2,4
            3-1
            8-3
        """.strip()

    def solve_a(self, data: str, undirected: bool = True) -> int:
        adj: dict[str, set[str]] = {}
        for line in data.splitlines():
            if not line.strip(): continue
            src, _, rhs = line.partition("-")
            src = src.strip()
            adj.setdefault(src, set())
            for dst in re.findall(r"\d+", rhs):
                adj[src].add(dst)
                adj.setdefault(dst, set())
                if undirected: adj[dst].add(src)

        def score(start: str):
            dist = {start: 0}
            q = deque([start])
            while q:
                cur = q.popleft()
                for nxt in adj[cur]:
                    if nxt not in dist:
                        dist[nxt] = dist[cur] + 1
                        q.append(nxt)
            return (-len(dist), max(dist.values()), sum(dist.values()), start)

        return min(adj, key=score, default=None)

    def solve_b(
        self,
        data: str,
        target_id: str = 2026,
        anchors: dict[str, tuple[float, float]] = {
            "1": (47, 30),
            "2": (29, 59),
            "3": (56, 35)
        }
    ) -> int:
        adj = self.parse_graph(data, undirected=True)
        grid_pos = self.embed_grid(adj, start="1")
        to_coord = self.fit_transform(grid_pos, anchors)
        return to_coord(str(target_id))

    def test_a(self) -> None:
        assert self.solve_a(self.test) == "6"

    def test_b(self) -> None:
        assert self.solve_b(self.test, 7, {"1": (11, 20), "2": (10, 22), "3": (12, 20),}) == (12.0, 22.0)
        

    def parse_graph(self, data: str, undirected: bool = True) -> dict[str, list[str]]:
        adj: dict[str, set[str]] = defaultdict(set)
        for line in data.splitlines():
            line = line.strip()
            if not line:
                continue
            src, _, rhs = line.partition("-")
            src = src.strip()
            adj.setdefault(src, set())
            for dst in re.findall(r"\d+", rhs):
                adj[src].add(dst)
                adj.setdefault(dst, set())
                if undirected:
                    adj[dst].add(src)
        return {k: sorted(v) for k, v in adj.items()}

    def fit_transform(self, grid_pos: dict[str, tuple[int, int]], anchors: dict[str, tuple[float, float]]):
        ids = [k for k in ["1", "2", "3"] if k in anchors and k in grid_pos]
        A = np.array([[grid_pos[i][0], grid_pos[i][1], 1.0] for i in ids], dtype=float)
        B = np.array([[anchors[i][0], anchors[i][1]] for i in ids], dtype=float)
        M, _, _, _ = np.linalg.lstsq(A, B, rcond=None)

        def to_coord(node_id: str) -> tuple[float, float]:
            gx, gy = grid_pos[node_id]
            tx, ty = np.array([gx, gy, 1.0], dtype=float) @ M
            return (round(float(tx), 6), round(float(ty), 6))

        return to_coord

    def embed_grid_fast(self, adj: dict[str, list[str]], start: str = "1") -> dict[str, tuple[int, int]]:
        """Breadth-First Search (BFS) with local greedy scoring"""
        dirs = [(1, 0), (-1, 0), (0, 1), (0, -1)]
        pos: dict[str, tuple[int, int]] = {start: (0, 0)}
        occupied: set[tuple[int, int]] = {(0, 0)}
        q = deque([start])

        while q:
            curr = q.popleft()
            cx, cy = pos[curr]

            unplaced = [nxt for nxt in adj.get(curr, []) if nxt not in pos]
            for nxt in unplaced:
                candidates = [(cx + dx, cy + dy) for dx, dy in dirs if (cx + dx, cy + dy) not in occupied]
                known_nbrs = [pos[n] for n in adj.get(nxt, []) if n in pos]

                def cell_score(cell: tuple[int, int]) -> tuple[int, int]:
                    x, y = cell
                    satisfied = sum(abs(x - kx) + abs(y - ky) == 1 for kx, ky in known_nbrs)
                    return (-satisfied, abs(x) + abs(y))

                best_cell = min(candidates, key=cell_score)
                pos[nxt] = best_cell
                occupied.add(best_cell)
                q.append(nxt)

        return pos

    def embed_grid(self, adj: dict[str, list[str]], start: str = "1") -> dict[str, tuple[int, int]]:
        """Iterative Depth-First Search (DFS) with backtracking"""
        if not adj: return {}
        dirs = ((1, 0), (-1, 0), (0, 1), (0, -1))
        adj_sets = {k: set(v) for k, v in adj.items()}
        all_nodes = sorted(adj.keys())
        root = start if start in adj_sets else all_nodes[0]
        pos: dict[str, tuple[int, int]] = {}
        grid_map: dict[tuple[int, int], str] = {}

        def is_valid_cell(node: str, x: int, y: int) -> bool:
            if (x, y) in grid_map: return False
            nbrs = adj_sets.get(node, set())

            for n in nbrs:
                if n in pos:
                    nx, ny = pos[n]
                    if abs(x - nx) + abs(y - ny) != 1: 
                        return False

            for dx, dy in dirs:
                occupant = grid_map.get((x + dx, y + dy))
                if occupant is not None and occupant not in nbrs:
                    return False

            return True

        def choose_next_node(unplaced: set[str]) -> str:
            best_node, best_score = None, (-1, -1, "")
            for n in unplaced:
                placed_count = sum(1 for nb in adj_sets[n] if nb in pos)
                total_deg = len(adj_sets[n])
                has_anchor = 1 if placed_count > 0 else 0
                score = (has_anchor, placed_count, total_deg)
                if best_node is None or score > best_score:
                    best_score, best_node = score, n
            return best_node 

        def get_candidates(node: str, total_nodes: int) -> list[tuple[int, int]]:
            placed_nbrs = [n for n in adj[node] if n in pos]
            if not placed_nbrs:
                limit = min(total_nodes, 50)
                cands = [
                    (x, y)
                    for x in range(-limit, limit + 1)
                    for y in range(-limit, limit + 1)
                    if (x, y) not in grid_map
                ]
                cands.sort(key=lambda c: abs(c[0]) + abs(c[1]))
                return [c for c in cands if is_valid_cell(node, c[0], c[1])]

            px, py = pos[placed_nbrs[0]]
            cands = [(px + dx, py + dy) for dx, dy in dirs]
            for other in placed_nbrs[1:]:
                ox, oy = pos[other]
                cands = [(x, y) for (x, y) in cands if abs(x - ox) + abs(y - oy) == 1]

            return [(x, y) for (x, y) in cands if is_valid_cell(node, x, y)]

        unplaced = set(all_nodes)
        first_node = root
        unplaced.remove(first_node)
        init_cands = [(0, 0)] if is_valid_cell(first_node, 0, 0) else get_candidates(first_node, len(all_nodes))
        if not init_cands:
            raise ValueError("Could not embed graph as a valid unit grid")

        stack: list[tuple[str, list[tuple[int, int]], int]] = [(first_node, init_cands, 0)]

        while stack:
            node, cands, idx = stack[-1]

            if node in pos:
                old_cell = pos.pop(node)
                del grid_map[old_cell]
                unplaced.add(node)

            placed_ok = False
            while idx < len(cands):
                cx, cy = cands[idx]
                idx += 1
                if is_valid_cell(node, cx, cy):
                    pos[node] = (cx, cy)
                    grid_map[(cx, cy)] = node
                    unplaced.discard(node)
                    stack[-1] = (node, cands, idx)
                    placed_ok = True
                    break

            if not placed_ok:
                stack.pop()
                continue

            if not unplaced:
                return pos

            next_node = choose_next_node(unplaced)
            next_cands = get_candidates(next_node, len(all_nodes))
            stack.append((next_node, next_cands, 0))

        raise ValueError("Could not embed graph as a valid unit grid")
