from solve import Solve

class Day04(Solve):
    day = 4
    title = "Perilous Pier"

    @property
    def data(self) -> str:
        return self.load_input("inputs/d04_input.txt")

    def solve_a(self, data: str) -> int:
        return sum(map(len,map(self.helper,data.split()))) 

    def solve_b(self, data: str) -> int:
        return len(self.helper(''.join(data.split()))) 

    def test_a(self) -> None:
        assert self.helper("rgbrgbrgbr")    == "rgb"
        assert self.helper("?rv")           == "vr"
        assert len(self.helper("o??v???y")) == 5
        assert len(self.helper("??bg?v??")) == 4
        assert len(self.helper("??b?????")) == 1
        assert len(self.helper("???"))      == 1

        test = self.solve_a("""
            rgbrgbrgbr
            ?rv
            o??v???y
            ??bg?v??
            ??b?????
            ???
        """.strip())
        assert test == 16, f"Result {test} should equal 16"

    def test_b(self) -> None:
        test = self.solve_b("""
            rro??
            ?g
            ?g???
            ??r?????
            ??g?
            ??
            yy?v?o
            ???v
            b?g??
            ?y??v?or
            ????r?o
            ??
            ?????
            ?r??v?r
        """.strip())
        assert test==16, f"Result {test} should equal 16"
        

    def helper(self, s: str, colors: str = "roygbv") -> str:
        if not (n := len(s)): return ""

        default_color = colors[0]
        known_idx: list[int] = []
        known_ch: list[str] = []

        for i, ch in enumerate(s):
            if ch != "?":
                known_idx.append(i)
                known_ch.append(ch)

        if not known_idx: return default_color

        buf: list[str | None] = [None] * n
        touched: list[int] = []

        for length in range(1, n + 1):
            ok = True
            touched.clear()

            for idx, ch in zip(known_idx, known_ch):
                slot = idx % length
                existing = buf[slot]
                if existing is None:
                    buf[slot] = ch
                    touched.append(slot)
                elif existing != ch:
                    ok = False
                    break

            if ok:
                out = [default_color] * length
                for slot in touched:
                    val = buf[slot]
                    if val is not None:
                        out[slot] = val
                return "".join(out)

            for slot in touched:
                buf[slot] = None

        return ""
