from functools import lru_cache
from collections import deque
from solve import Solve
from math import prod
import numpy as np
import heapq

class Day10(Solve):
    day = 10
    title = "Icy Expanse"

    DIRECTIONS = [
        (-1, 0, 'U'),
        (1, 0, 'D'),
        (0, -1, 'L'),
        (0, 1, 'R')
    ]

    @property
    def data(self) -> str:
        return self.load_input("inputs/d10_input.txt")

    def __init__(self, *args, **kwargs): 
        self.test = self.load_input("inputs/d10_test.txt")

    def solve_a(self, data: str) -> int:
        return prod(self.load_maze(d).solve_individual()["total_steps"] for d in data.split("\n\n"))

    def solve_b(self, data: str) -> int:
        return prod(self.load_maze(d).solve_broadcast()["total_steps"] for d in data.split("\n\n"))

    def test_a(self) -> None:
        test = [self.load_maze(d).solve_individual() for d in self.test.split("\n\n")]
        assert test[0]["total_steps"] == 28
        ref = (8, "DDDDRRRR"), (8, "RRRRDDDD"), (12, "DDDDRRUURRDD")
        for i, solution in enumerate(test[0]["solutions"]):
            assert solution['steps'], solution['moves'] == ref[i]
        assert self.solve_a(self.test) == 48384

    def test_b(self) -> None:
        ref = "RRRRDLLLLDDDDRRUURRDD", "DDRRRRDDLLDRDRRR", "RRRLDLLDDDDRRDDRRRRUULLLUURRRRDDDD"
        test = [self.load_maze(d).solve_broadcast() for d in self.test.split("\n\n")]
        assert all(len(a) == b["total_steps"] for a,b in zip(ref,test))

    def load_maze(self, maze: str):
        self.grid = [list(line.strip()) for line in maze.strip().splitlines()]
        self.rows, self.cols = len(self.grid), len(self.grid[0])
        self.robots, self.shelters = [], []

        for r in range(self.rows):
            for c in range(self.cols):
                if self.grid[r][c] == '@':
                    self.robots.append((r, c))
                elif self.grid[r][c] == 'S':
                    self.shelters.append((r, c))

        if len(self.robots) != len(self.shelters):
            raise ValueError("Number of robots and shelters must match")
        return self

    def is_walkable(self, r, c):
        return (
            0 <= r < self.rows
            and 0 <= c < self.cols
            and self.grid[r][c] != '#'
        )

    def move_robot(self, position, dr, dc):
        return (position,((nr:=position[0]+dr), (nc:=position[1]+dc)))[self.is_walkable(nr, nc)]

    def bfs(self, start):
        """Find shortest paths from one position to all reachable cells."""

        queue = deque([start])
        parent = {start: None}
        move_used = {}
        while queue:
            current = queue.popleft()
            for dr, dc, instruction in self.DIRECTIONS:
                nxt = self.move_robot(current, dr, dc)
                if nxt == current or nxt in parent: continue

                queue.append(nxt)
                parent[nxt] = current
                move_used[nxt] = instruction

        paths = {}
        for shelter in self.shelters:
            if shelter not in parent: continue
            path, current = [], shelter
            while current != start:
                path.append(move_used[current])
                current = parent[current]

            paths[shelter] = ''.join(reversed(path))

        return paths

    def solve_individual(self):
        if (n:=len(self.robots)) == 0:
            return {"total_steps": 0, "solutions": []}
        distances = [self.bfs(robot) for robot in self.robots]

        @lru_cache(None)
        def dp(robot_idx, mask):
            if robot_idx == n: return 0

            best = float('inf')
            for j, shelter in enumerate(self.shelters):
                if mask & (1 << j): continue
                if (path:=distances[robot_idx].get(shelter)) is None: continue

                cost = len(path) + dp(
                    robot_idx + 1,
                    mask | (1 << j)
                )
                best = min(best, cost)
            return best

        if (minimum:=dp(0, 0)) == float('inf'): return None

        solutions, mask = [], 0
        for i, robot in enumerate(self.robots):
            for j, shelter in enumerate(self.shelters):
                if mask & (1 << j): continue
                if (path:=distances[i].get(shelter)) is None: continue

                next_mask = mask | (1 << j)
                if len(path) + dp(i + 1, next_mask) == dp(i, mask):
                    solutions.append({
                        "robot": robot,
                        "shelter": shelter,
                        "moves": path,
                        "steps": len(path)
                    })

                    mask = next_mask
                    break
        return {
            "total_steps": minimum,
            "solutions": solutions
        }

    def solve_broadcast(self):
        if not self.robots:
            return {
                "total_steps": 0,
                "moves": "",
                "final_positions": [],
            }

        rows, cols = self.rows, self.cols
        size, k = rows * cols, len(self.robots)
        start_positions = tuple(sorted(r * cols + c for r, c in self.robots))
        shelters = {r * cols + c for r, c in self.shelters}

        if all(pos in shelters for pos in start_positions):
            return {
                "total_steps": 0,
                "moves": "",
                "final_positions": [(pos // cols, pos % cols) for pos in start_positions],
            }

        # 1. Precompute forward transitions: transitions[pos][dir_idx] -> next_pos
        # Order: 0='U', 1='D', 2='L', 3='R'
        directions = ((-1, 0), (1, 0), (0, -1), (0, 1))
        instructions = "UDLR"
        transitions = [[0] * 4 for _ in range(size)]
        reverse_edges = [[] for _ in range(size)]

        for pos in range(size):
            r, c = divmod(pos, cols)
            for d_idx, (dr, dc) in enumerate(directions):
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols and self.grid[nr][nc] != "#":
                    nxt = nr * cols + nc
                else:
                    nxt = pos
                transitions[pos][d_idx] = nxt
                reverse_edges[nxt].append(pos)

        # 2. Reverse BFS from all shelters to get exact shortest distance to ANY shelter
        inf = size + 1
        min_dist = [inf] * size
        rev_queue = deque()
        for s in shelters:
            min_dist[s] = 0
            rev_queue.append(s)

        while rev_queue:
            curr = rev_queue.popleft()
            nd = min_dist[curr] + 1
            for prev in reverse_edges[curr]:
                if nd < min_dist[prev]:
                    min_dist[prev] = nd
                    rev_queue.append(prev)

        if any(min_dist[pos] >= inf for pos in start_positions):
            return None

        # 3. Pack sorted k positions into a single int when small enough
        bits = max(1, (size - 1).bit_length())
        mask_unit = (1 << bits) - 1
        use_int_state = (k * bits) <= 62

        def encode(positions):
            if not use_int_state:
                return positions
            val = 0
            for p in positions:
                val = (val << bits) | p
            return val

        def decode(state):
            if not use_int_state:
                return state
            out = [0] * k
            for idx in range(k - 1, -1, -1):
                out[idx] = state & mask_unit
                state >>= bits
            return tuple(out)

        def heuristic(positions):
            return max(min_dist[p] for p in positions)

        start_key = encode(start_positions)
        # parent[key] = (prev_key, move_char)
        parent = {start_key: None}
        best_g = {start_key: 0}

        h0 = heuristic(start_positions)
        pq = [(h0, 0, start_key)]

        while pq:
            _, g, curr_key = heapq.heappop(pq)
            if g > best_g.get(curr_key, inf): continue

            curr_positions = decode(curr_key)
            for d_idx, move_char in enumerate(instructions):
                nxt_positions = tuple(
                    sorted(transitions[pos][d_idx] for pos in curr_positions)
                )

                # Prune if any robot can no longer reach any shelter
                if any(min_dist[p] >= inf for p in nxt_positions): continue

                nxt_key = encode(nxt_positions)
                if (ng:=g+1) < best_g.get(nxt_key, inf):
                    best_g[nxt_key] = ng
                    parent[nxt_key] = (curr_key, move_char)

                    if all(p in shelters for p in nxt_positions):
                        moves, trace = [], nxt_key
                        while trace != start_key:
                            prev_k, ch = parent[trace]
                            moves.append(ch)
                            trace = prev_k
                        moves.reverse()
                        return {
                            "total_steps": len(moves),
                            "moves": "".join(moves),
                            "final_positions": [(p // cols, p % cols) for p in nxt_positions],
                        }

                    heapq.heappush(pq, (ng + heuristic(nxt_positions), ng, nxt_key))
        return None
