from solve import Solve

class Day03(Solve):
    day = 3
    title = "Foggy Forest"

    @property
    def data(self) -> str:
        return self.load_input("inputs/d03_input.txt")

    def solve_a(self, data: str) -> int: 
        data = data.splitlines()
        l = min((m:=len(data)),(n:=len(data[0])))

        res = 0
        for i in range(l):
            for j in range(l):
                for d in range(1, l - max(i, j)):
                    res += data[i][j] == data[i][j + d] == data[i + d][j] == data[i + d][j + d] == "#"
        return res

    def solve_b(self, data: str) -> int: 
        return self.solve_b2(data.splitlines())

    def test_a(self) -> None: 
        assert self.solve_a("#...#\n.....\n.....\n.....\n#...#") == 1
        assert self.solve_a(".#..#\n.....\n.....\n.#..#\n.....") == 1
        assert self.solve_a(".....\n.....\n.##..\n.##..\n.....") == 1
        assert self.solve_a("#.###\n.##.#\n##.##\n.#.#.\n.##.#") == 1
        assert self.solve_a("#..#\n.##.\n.##.\n#..#") == 2
        assert self.solve_a("#...#\n.....\n..#.#\n.....\n#.#.#") == 2
        assert self.solve_a("#...#..\n.......\n..#...#\n.......\n#...#..\n.......\n..#...#") == 2
        assert self.solve_a(".##..\n.##.#\n.....\n#.##.\n..##.") == 2
        assert self.solve_a("#.#.#\n.....\n#.#.#\n.....\n#.#.#") == 5
        assert self.solve_a("#####\n#####\n#####\n#####\n#####") == 30

    def test_b(self) -> None: 
        assert self.solve_b("#...#\n.....\n.....\n.....\n#...#") == 1
        assert self.solve_b(".#...\n....#\n.....\n#....\n...#.") == 1
        assert self.solve_b("..#..\n.....\n#...#\n.....\n..#..") == 1
        assert self.solve_b("....#..\n.......\n#......\n.......\n......#\n.......\n..#....") == 1
        assert self.solve_b("#..#..#\n.......\n.......\n#..#..#\n.......\n.......\n#..#..#") == 6
        assert self.solve_b("..#....\n....#..\n.#....#\n...#...\n#....#.\n..#....\n....#..") == 6
        assert self.solve_b("#.###\n.##.#\n##.##\n.#.#.\n.##.#") == 5
        assert self.solve_b("#######\n#######\n#######\n#######\n#######\n#######\n#######") == 196

    def solve_b1(self, grid):
        rows = len(grid)
        cols = len(grid[0]) if rows else 0
        found = set()

        def is_hash(r, c):
            return 0 <= r < rows and 0 <= c < cols and grid[r][c] == "#"

        # 1. Axis-aligned squares: top-left (r, c), step d >= 1
        for r in range(rows):
            for c in range(cols):
                if not is_hash(r, c):
                    continue
                for d in range(1, max(rows, cols)):
                    pts = ((r, c), (r, c + d), (r + d, c), (r + d, c + d))
                    if all(is_hash(x, y) for x, y in pts):
                        found.add(frozenset(pts))

        # 2. Rotated squares: center (cr, cc) with half-integer or integer coords
        # Multiply coordinates by 2 so every square center (even between grid cells)
        # has exact integer coordinates (cr2, cc2).
        for cr2 in range(2 * rows - 1):
            for cc2 in range(2 * cols - 1):
                for dr2 in range(0, 2 * rows):
                    for dc2 in range(1, 2 * cols):
                        # Corners in doubled coordinates: (cr2 +- dr2, cc2 +- dc2) rotated
                        c1 = (cr2 + dr2, cc2 + dc2)
                        c2 = (cr2 + dc2, cc2 - dr2)
                        c3 = (cr2 - dr2, cc2 - dc2)
                        c4 = (cr2 - dc2, cc2 + dr2)

                        # Convert back to grid indices; skip if not whole numbers
                        grid_pts = []
                        valid = True
                        for x2, y2 in (c1, c2, c3, c4):
                            if x2 % 2 != 0 or y2 % 2 != 0:
                                valid = False
                                break
                            gx, gy = x2 // 2, y2 // 2
                            if not is_hash(gx, gy):
                                valid = False
                                break
                            grid_pts.append((gx, gy))

                        if valid and len(set(grid_pts)) == 4:
                            found.add(frozenset(grid_pts))

        return len(found)

    def solve_b2(self, grid):
        rows = len(grid)
        cols = len(grid[0]) if rows else 0
        hashes = [(r, c) for r in range(rows) for c in range(cols) if grid[r][c] == "#"]
        hash_set = set(hashes)
        found = set()
        n = len(hashes)

        for i in range(n):
            x1, y1 = hashes[i]
            for j in range(i + 1, n):
                x2, y2 = hashes[j]
                dx = x2 - x1
                dy = y2 - y1

                # Case 1: (x1, y1) -> (x2, y2) is a side of the square
                for sign in (-1, 1):
                    px, py = -sign * dy, sign * dx
                    c3 = (x1 + px, y1 + py)
                    c4 = (x2 + px, y2 + py)
                    if c3 in hash_set and c4 in hash_set:
                        found.add(frozenset(((x1, y1), (x2, y2), c3, c4)))

                # Case 2: (x1, y1) -> (x2, y2) is a diagonal of the square
                # Midpoint is ((x1+x2)/2, (y1+y2)/2); half-diagonal rotated 90 deg is (-dy/2, dx/2)
                sx2, sy2 = x1 + x2, y1 + y2
                if (sx2 - dy) % 2 == 0 and (sy2 + dx) % 2 == 0 and (sx2 + dy) % 2 == 0 and (sy2 - dx) % 2 == 0:
                    c3 = ((sx2 - dy) // 2, (sy2 + dx) // 2)
                    c4 = ((sx2 + dy) // 2, (sy2 - dx) // 2)
                    if c3 in hash_set and c4 in hash_set:
                        found.add(frozenset(((x1, y1), (x2, y2), c3, c4)))

        return len(found)
