from dataclasses import dataclass
from solve import Solve
import re

class Day11(Solve):
    day = 11
    title = "Sprawling Warehouse"

    Interval = tuple[int, int]
    INF = 10**18
    MAX_MATERIALIZE_SPAN = 10_000_000

    OPS: dict[str, Callable[[int, int], bool]] = {
        "<": lambda a, b: a < b,
        ">": lambda a, b: a > b,
        "<=": lambda a, b: a <= b,
        ">=": lambda a, b: a >= b,
        "==": lambda a, b: a == b,
        "!=": lambda a, b: a != b,
    }

    LINE_RE = re.compile(
        r"""
        ^\s*
        (?P<target>[A-Za-z_]\w*)\s*=\s*
        (?P<expr>.+?)
        (?:\s+if\s+(?P<cond_var>[A-Za-z_]\w*)\s*(?P<op><=|>=|==|!=|<|>)\s*(?P<thresh>-?\d+))?
        \s*$
        """,
        re.VERBOSE,
    )

    EXPR_PATTERNS: list[tuple[re.Pattern[str], str, str]] = [
        (re.compile(r"^(?P<var>[A-Za-z_]\w*)\s*\+\s*(?P<val>-?\d+)$"), "add_const", "addition"),
        (re.compile(r"^(?P<val>-?\d+)\s*-\s*(?P<var>[A-Za-z_]\w*)$"), "sub_from_const", "subtraction"),
    ]

    @dataclass(frozen=True)
    class Condition:
        var: str
        op: str
        threshold: int

        def check(self, env: dict[str, int]) -> bool:
            return Day11.OPS[self.op](env[self.var], self.threshold)

    @dataclass(frozen=True)
    class Assignment:
        target: str
        kind: str
        operand: int
        condition: Day11.Condition | None = None

        def apply(self, env: dict[str, int]) -> None:
            if self.condition is not None and not self.condition.check(env):
                return
            env[self.target] = Day11.apply_op(self.kind, self.operand, env[self.target])

    def __init__(self, *args, **kwargs) -> None:
        self.acc = 2026
        self.test = self.load_input("inputs/d11_test.txt")

    @property
    def data(self) -> str:
        return self.load_input("inputs/d11_input.txt")

    def solve_a(self, data: str) -> int:
        assignments = self.parse_program(data)
        env = self.run_program(assignments, initial_acc=self.acc)
        return env["acc"]

    def solve_b(self, data: str) -> int:
        assignments = self.parse_program(data)
        intervals = self.find_initial_intervals(
            assignments,
            target_value=self.acc,
            min_val=None,
            max_val=None,
        )
        return self.count_interval_values(intervals)

    def test_a(self) -> None:
        assert self.solve_a(self.test) == 3545

    def test_b(self) -> None:
        assert self.solve_b(self.test) == 40

    @staticmethod
    def apply_op(kind: str, operand: int, value: int) -> int:
        if kind == "add_const": return value + operand
        if kind == "sub_from_const": return operand - value
        raise ValueError(f"Unknown operation kind: {kind!r}")

    @classmethod
    def _parse_expr(cls, expr: str, target: str) -> tuple[str, int]:
        for pattern, kind, label in cls.EXPR_PATTERNS:
            if match := pattern.match(expr):
                if match.group("var") != target:
                    raise ValueError(f"Expected {target} in {label} expression: {expr!r}")
                return kind, int(match.group("val"))
        raise ValueError(f"Unsupported expression {expr!r}")

    @classmethod
    def parse_line(cls, line: str) -> Assignment:
        match = cls.LINE_RE.match(line)
        if not match:
            raise ValueError(f"Cannot parse line: {line!r}")

        target = match.group("target")
        kind, operand = cls._parse_expr(match.group("expr").strip(), target)

        cond = None
        if match.group("cond_var") is not None:
            cond = cls.Condition(
                var=match.group("cond_var"),
                op=match.group("op"),
                threshold=int(match.group("thresh")),
            )

        return cls.Assignment(target=target, kind=kind, operand=operand, condition=cond)

    @classmethod
    def parse_program(cls, text: str) -> list[Assignment]:
        return [
            cls.parse_line(line)
            for raw_line in text.splitlines()
            if (line := raw_line.strip()) and not line.startswith("#")
        ]

    @staticmethod
    def run_program(assignments: list[Assignment], initial_acc: int = 0) -> dict[str, int]:
        env = {"acc": initial_acc}
        for stmt in assignments:
            stmt.apply(env)
        return env

    @staticmethod
    def _intersect(a: Interval, b: Interval) -> Interval | None:
        lo, hi = max(a[0], b[0]), min(a[1], b[1])
        return (lo, hi) if lo <= hi else None

    @staticmethod
    def _normalize(intervals: list[Interval]) -> list[Interval]:
        valid = sorted((lo, hi) for lo, hi in intervals if lo <= hi)
        if not valid: return []

        merged = [valid[0]]
        for lo, hi in valid[1:]:
            prev_lo, prev_hi = merged[-1]
            if lo <= prev_hi + 1:
                merged[-1] = (prev_lo, max(prev_hi, hi))
            else:
                merged.append((lo, hi))
        return merged

    @classmethod
    def _intersect_all(cls, first: list[Interval], second: list[Interval]) -> list[Interval]:
        hits = [
            inter
            for a in first
            for b in second
            if (inter := cls._intersect(a, b)) is not None
        ]
        return cls._normalize(hits)

    @classmethod
    def _apply_bounds(
        cls,
        intervals: list[Interval],
        min_val: int | None = None,
        max_val: int | None = None,
    ) -> list[Interval]:
        if min_val is None and max_val is None: return intervals
        bound: Interval = (
            min_val if min_val is not None else -cls.INF,
            max_val if max_val is not None else cls.INF,
        )
        return cls._intersect_all(intervals, [bound])

    @classmethod
    def _condition_intervals(cls, cond: Condition) -> tuple[list[Interval], list[Interval]]:
        """Return (true_intervals, false_intervals) for a Condition on 'acc'."""
        if cond.var != "acc":
            raise ValueError(f"Unsupported condition variable: {cond.var!r}")

        t = cond.threshold
        inf = cls.INF
        table: dict[str, tuple[list[Interval], list[Interval]]] = {
            "<": ([(-inf, t - 1)], [(t, inf)]),
            "<=": ([(-inf, t)], [(t + 1, inf)]),
            ">": ([(t + 1, inf)], [(-inf, t)]),
            ">=": ([(t, inf)], [(-inf, t - 1)]),
            "==": ([(t, t)], [(-inf, t - 1), (t + 1, inf)]),
            "!=": ([(-inf, t - 1), (t + 1, inf)], [(t, t)]),
        }
        if cond.op not in table:
            raise ValueError(f"Unsupported operator: {cond.op!r}")
        return table[cond.op]

    @classmethod
    def _invert_on_domain(
        cls,
        stmt: Assignment,
        out_iv: Interval,
        domain_iv: Interval,
    ) -> Interval | None:
        """Invert stmt when its condition holds on domain_iv, mapping into out_iv."""
        lo, hi = out_iv
        if stmt.kind == "add_const":
            pre_iv = (lo - stmt.operand, hi - stmt.operand)
        elif stmt.kind == "sub_from_const":
            pre_iv = (stmt.operand - hi, stmt.operand - lo)
        else:
            raise ValueError(f"Unknown operation kind: {stmt.kind!r}")
        return cls._intersect(pre_iv, domain_iv)

    @staticmethod
    def _map_branch(
        intervals: list[Interval],
        domains: list[Interval],
        transform: Callable[[Interval, Interval], Interval | None],
    ) -> list[Interval]:
        return [
            mapped
            for iv in intervals
            for dom in domains
            if (mapped := transform(iv, dom)) is not None
        ]

    @classmethod
    def _step_backward(cls, stmt: Assignment, intervals: list[Interval]) -> list[Interval]:
        if stmt.target != "acc":
            raise ValueError(f"Unsupported assignment target: {stmt.target!r}")

        if stmt.condition is None:
            true_domains: list[Interval] = [(-cls.INF, cls.INF)]
            false_domains: list[Interval] = []
        else:
            true_domains, false_domains = cls._condition_intervals(stmt.condition)

        branches: list[tuple[list[Interval], Callable[[Interval, Interval], Interval | None]]] = [
            (true_domains, lambda iv, dom: cls._invert_on_domain(stmt, iv, dom)),
            (false_domains, lambda iv, dom: cls._intersect(iv, dom)),
        ]

        candidates = [
            mapped
            for domains, mapper in branches
            for iv in intervals
            for dom in domains
            if (mapped := mapper(iv, dom)) is not None
        ]
        return cls._normalize(candidates)

    @classmethod
    def find_initial_intervals(
        cls,
        assignments: list[Assignment],
        target_value: int = 2026,
        min_val: int | None = None,
        max_val: int | None = None,
    ) -> list[Interval]:
        """Return normalized [lo, hi] intervals of initial 'acc' values."""
        intervals: list[Interval] = [(target_value, target_value)]
        for stmt in reversed(assignments):
            intervals = cls._step_backward(stmt, intervals)
            if not intervals:
                return []
        return cls._apply_bounds(intervals, min_val=min_val, max_val=max_val)

    @classmethod
    def materialize_intervals(
        cls,
        intervals: list[Interval],
        max_span: int = MAX_MATERIALIZE_SPAN,
    ) -> list[int]:
        values: list[int] = []
        for lo, hi in intervals:
            span = hi - lo
            if span < 0:
                continue
            if span > max_span:
                raise ValueError(
                    f"Interval [{lo}, {hi}] has span {span}, exceeding max_span={max_span}."
                )
            values.extend(range(lo, hi + 1))
        return values

    @classmethod
    def find_initial_values(
        cls,
        assignments: list[Assignment],
        target_value: int = 2026,
        min_val: int | None = None,
        max_val: int | None = None,
        max_span: int = MAX_MATERIALIZE_SPAN,
    ) -> list[int]:
        """Return sorted initial 'acc' values that produce target_value at program end."""
        intervals = cls.find_initial_intervals(
            assignments,
            target_value=target_value,
            min_val=min_val,
            max_val=max_val,
        )
        return cls.materialize_intervals(intervals, max_span=max_span)

    @staticmethod
    def count_interval_values(intervals: list[Interval]) -> int:
        return sum(hi - lo + 1 for lo, hi in intervals if hi >= lo)
