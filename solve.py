from collections.abc import Callable
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any
import time
import sys

class Solve(ABC):
    """Base runner for a two-part puzzle day.

    Subclasses should document the problem summary, solution approach,
    and time/space complexity in their class docstring.
    """
    ROOT_DIR = Path(__file__).resolve().parent
    INPUT_DIR = ROOT_DIR / "inputs"
    TITLE_WIDTH = 21

    day: int
    title: str

    @property
    @abstractmethod
    def data(self) -> str:
        """Full puzzle input text that subclasses must provide."""

    def load_input(self, filename: str | Path) -> str:
        """Load puzzle input relative to the project root."""
        path = Path(filename)

        if not path.is_absolute():
            path = self.ROOT_DIR / path

        try:
            return path.read_text(encoding="utf-8")
        except FileNotFoundError:
            return ""

    @abstractmethod
    def test_a(self) -> None:
        """Assert Part A behavior on sample cases."""

    @abstractmethod
    def solve_a(self, data: str) -> Any:
        """Compute and return the Part A answer for ``data``."""

    @abstractmethod
    def test_b(self) -> None:
        """Assert Part B behavior on sample cases."""

    @abstractmethod
    def solve_b(self, data: str) -> Any:
        """Compute and return the Part B answer for ``data``."""

    def _run_part(
        self,
        run_test: bool,
        test_fn: Callable[[], None],
        solve_fn: Callable[[str], Any],
        data: str,
    ) -> tuple[Any, bool]:
        """Run ``test_fn`` if requested, then execute ``solve_fn(data)`` when input exists."""
        if run_test:
            try:
                test_fn()
            except AssertionError as exc:
                detail = f": {exc}" if str(exc) else ""
                return f"[Test Failed{detail}]", False

        if not data.strip():
            return "<no input>", True

        try:
            return solve_fn(data), True
        except NotImplementedError:
            return "<not implemented>", True

    def run(
        self,
        test: bool = True,
        output: bool = True,
    ) -> tuple[Any, Any]:
        """Run tests and solvers for Parts A and B, returning ``(answer_a, answer_b)``."""
        start = time.perf_counter()
        answer_a, passed_a = self._run_part(test, self.test_a, self.solve_a, self.data)
        answer_b, passed_b = self._run_part(test, self.test_b, self.solve_b, self.data)
        elapsed_ms = (time.perf_counter() - start) * 1000

        use_color = sys.stdout.isatty()
        green   = "\033[32m" if use_color else ""
        red     = "\033[31m" if use_color else ""
        cyan    = "\033[36m" if use_color else ""
        dim     = "\033[2m"  if use_color else ""
        reset   = "\033[0m"  if use_color else ""

        if not test:
            status = f"{dim}SKIP{reset}"
        elif passed_a and passed_b:
            status = f"{green}PASS{reset}"
        elif not passed_a and not passed_b:
            status = f"{red}FAIL BOTH{reset}"
        elif not passed_a:
            status = f"{red}FAIL A{reset}"
        else:
            status = f"{red}FAIL B{reset}"

        prefix = f"[ Day {self.day:02d} - {self.title:<{self.TITLE_WIDTH}} ]"
        timing = f"{dim}({elapsed_ms:6.1f} ms){reset}"

        if output:
            print(f"{prefix} {status}  {timing}")
            print(f"  A: {cyan}{answer_a}{reset}")
            print(f"  B: {cyan}{answer_b}{reset}")
            print()
        elif test:
            print(f"{prefix} {status}  {timing}")

        return answer_a, answer_b
