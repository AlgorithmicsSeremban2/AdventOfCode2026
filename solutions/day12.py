from collections import deque
from solve import Solve
import heapq
import math
import re

class Day12(Solve):
    day = 12
    title = "Unfathomable Workshop"

    DIRS = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    SIDES = ("N", "S", "W", "E")
    OPPOSITE = {
        "N": "S",
        "S": "N",
        "W": "E",
        "E": "W",
    }
    STEP_DELTA = {
        "N": (-1, 0),
        "S": (1, 0),
        "W": (0, -1),
        "E": (0, 1),
    }
    HEADER_RE = re.compile(r'^(?:Room\s+)?"?([^":]+)"?\s*:\s*$')

    @property
    def data(self) -> str:
        return self.load_input("inputs/d12_input.txt")

    def __init__(self, *args, **kwargs): 
        self.test = self.load_input("inputs/d12_test.txt")

    def solve_a(self, data: str) -> int:
        return self.fewest_steps_left_to_right(data, recursive_expansions=8)

    def solve_b(self, data: str) -> int:
        return 

    def test_a(self) -> None:
        assert self.solve_a(self.test) == 19472200

    def test_b(self) -> None:
        pass

    def parse_schematic(self, text):
        raw_lines = [line.strip() for line in text.splitlines()]
        rooms = {}
        i = 0

        while i < len(raw_lines):
            line = raw_lines[i]

            if not line:
                i += 1
                continue

            match = self.HEADER_RE.match(line)

            if not match:
                raise ValueError(
                    f"Unexpected line {i + 1}: {line!r}"
                )

            name = match.group(1).strip()
            i += 1

            while i < len(raw_lines) and not raw_lines[i]:
                i += 1

            rec_grid = []

            while i < len(raw_lines):
                line = raw_lines[i]

                if not line or self.HEADER_RE.match(line):
                    break

                if set(line) <= {"#", "."}:
                    break

                rec_grid.append(line)
                i += 1

            n = len(rec_grid)

            if n == 0 or any(len(row) != n for row in rec_grid):
                raise ValueError(
                    f"Invalid recursive grid in room {name}"
                )

            while i < len(raw_lines) and not raw_lines[i]:
                i += 1

            mundane_grid = []

            while i < len(raw_lines) and len(mundane_grid) < n:
                line = raw_lines[i]

                if line:
                    mundane_grid.append(line)

                i += 1

            if (
                len(mundane_grid) != n
                or any(len(row) != n for row in mundane_grid)
            ):
                raise ValueError(
                    f"Invalid mundane grid in room {name}"
                )

            rooms[name] = (rec_grid, mundane_grid)

        return rooms


    def edge_openings(self, grid, side):
        n = len(grid)
        last = n - 1

        if side == "N":
            return [(0, c) for c in range(n) if grid[0][c] == "."]

        if side == "S":
            return [(last, c) for c in range(n) if grid[last][c] == "."]

        if side == "W":
            return [(r, 0) for r in range(n) if grid[r][0] == "."]

        if side == "E":
            return [(r, last) for r in range(n) if grid[r][last] == "."]

        raise ValueError(f"Unknown side: {side}")


    def bfs_mundane_ports(self, grid):
        n = len(grid)

        ports = []

        for side in self.SIDES:
            for cell in self.edge_openings(grid, side):
                ports.append((side, cell))

        port_to_idx = {
            port: idx for idx, port in enumerate(ports)
        }

        k = len(ports)
        dist = [[math.inf] * k for _ in range(k)]

        for start_idx, (_, (sr, sc)) in enumerate(ports):
            grid_dist = [[-1] * n for _ in range(n)]

            grid_dist[sr][sc] = 0
            q = deque([(sr, sc)])

            while q:
                r, c = q.popleft()

                for dr, dc in self.DIRS:
                    nr = r + dr
                    nc = c + dc

                    if (
                        0 <= nr < n
                        and 0 <= nc < n
                        and grid[nr][nc] == "."
                        and grid_dist[nr][nc] == -1
                    ):
                        grid_dist[nr][nc] = grid_dist[r][c] + 1
                        q.append((nr, nc))

            for end_idx, (_, (er, ec)) in enumerate(ports):
                if grid_dist[er][ec] != -1:
                    dist[start_idx][end_idx] = grid_dist[er][ec]

        return ports, port_to_idx, dist


    def solve_depth(self, rooms, base_ports, base_port_idx, depth_dists, depth):
        if depth == 0:
            return depth_dists

        prev = self.solve_depth(
            rooms,
            base_ports,
            base_port_idx,
            depth_dists,
            depth - 1,
        )

        next_dists = {}

        for room_name, (rec_grid, _) in rooms.items():
            n = len(rec_grid)
            last = n - 1

            # Create graph nodes.
            nodes = []
            node_id = {}

            for br in range(n):
                for bc in range(n):
                    sub_type = rec_grid[br][bc]

                    for p_idx in range(len(base_ports[sub_type])):
                        nid = len(nodes)
                        nodes.append((br, bc, p_idx))
                        node_id[(br, bc, p_idx)] = nid

            m = len(nodes)
            adj = [[] for _ in range(m)]

            # Internal transitions.
            for br in range(n):
                for bc in range(n):
                    sub_type = rec_grid[br][bc]
                    sub_dist = prev[sub_type]

                    k = len(base_ports[sub_type])

                    for a in range(k):
                        u = node_id[(br, bc, a)]

                        for b in range(k):
                            if a == b:
                                continue

                            cost = sub_dist[a][b]

                            if cost != math.inf:
                                v = node_id[(br, bc, b)]
                                adj[u].append((v, cost))

            # Crossings between adjacent sub-rooms.
            for br in range(n):
                for bc in range(n):
                    sub_type = rec_grid[br][bc]

                    for p_idx, (side, (pr, pc)) in enumerate(
                        base_ports[sub_type]
                    ):
                        dr, dc = self.STEP_DELTA[side]

                        nbr = br + dr
                        nbc = bc + dc

                        if not (0 <= nbr < n and 0 <= nbc < n):
                            continue

                        nb_type = rec_grid[nbr][nbc]
                        opposite_side = self.OPPOSITE[side]

                        for np_idx, (nside, (npr, npc)) in enumerate(
                            base_ports[nb_type]
                        ):
                            if nside != opposite_side:
                                continue

                            aligned = (
                                pr == npr
                                if side in ("W", "E")
                                else pc == npc
                            )

                            if aligned:
                                u = node_id[(br, bc, p_idx)]
                                v = node_id[(nbr, nbc, np_idx)]

                                adj[u].append((v, 1))

            # Find outer boundary nodes.
            outer_ports = base_ports[room_name]
            outer_nodes = []

            for side, (r, c) in outer_ports:
                if side == "N":
                    br, bc = 0, c
                elif side == "S":
                    br, bc = last, c
                elif side == "W":
                    br, bc = r, 0
                else:
                    br, bc = r, last

                sub_type = rec_grid[br][bc]

                p_idx = base_port_idx[sub_type][(side, (r, c))]

                outer_nodes.append(
                    node_id[(br, bc, p_idx)]
                )

            o_len = len(outer_nodes)

            outer_dist = [
                [math.inf] * o_len
                for _ in range(o_len)
            ]

            # Map graph nodes to outer port indices.
            outer_map = {}

            for idx, node in enumerate(outer_nodes):
                outer_map.setdefault(node, []).append(idx)

            # Dijkstra from each outer port.
            for source_idx, source in enumerate(outer_nodes):
                dist = [math.inf] * m
                dist[source] = 0

                remaining = o_len - 1

                targets = {
                    node: indices.copy()
                    for node, indices in outer_map.items()
                    if node != source
                }

                heap = [(0, source)]

                outer_dist[source_idx][source_idx] = 0

                while heap and remaining:
                    d, u = heapq.heappop(heap)

                    if d != dist[u]:
                        continue

                    # Check whether this is an outer port.
                    if u in targets:
                        indices = targets.pop(u)

                        for target_idx in indices:
                            outer_dist[source_idx][target_idx] = d

                        remaining -= len(indices)

                        if remaining == 0:
                            break

                    # Relax edges.
                    for v, cost in adj[u]:
                        nd = d + cost

                        if nd < dist[v]:
                            dist[v] = nd
                            heapq.heappush(heap, (nd, v))

            next_dists[room_name] = outer_dist

        return next_dists


    def fewest_steps_left_to_right(self, schematic_text, recursive_expansions):
        rooms = self.parse_schematic(schematic_text)

        base_ports = {}
        base_port_idx = {}
        depth_0_dists = {}

        for name, (_, mundane_grid) in rooms.items():
            ports, p_idx, d0 = self.bfs_mundane_ports(mundane_grid)

            base_ports[name] = ports
            base_port_idx[name] = p_idx
            depth_0_dists[name] = d0

        total_depth = recursive_expansions + 1

        dists = self.solve_depth(
            rooms,
            base_ports,
            base_port_idx,
            depth_0_dists,
            total_depth,
        )

        if "T" not in base_ports:
            raise ValueError('Missing outer room "T"')

        t_ports = base_ports["T"]
        t_dist = dists["T"]

        left_indices = [
            idx
            for idx, (side, _) in enumerate(t_ports)
            if side == "W"
        ]

        right_indices = [
            idx
            for idx, (side, _) in enumerate(t_ports)
            if side == "E"
        ]

        best = math.inf

        for li in left_indices:
            for ri in right_indices:
                best = min(best, t_dist[li][ri])

        if best == math.inf:
            raise ValueError("No path from left edge to right edge")

        return int(best)
