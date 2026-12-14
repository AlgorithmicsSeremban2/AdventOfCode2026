![Advent of Code 2026](https://capsule-render.vercel.app/api?type=waving&color=0:2d0057,50:6a0dad,100:9b59b6&fontColor=FFD700&height=230&section=header&text=Advent%20of%20Code%202026&fontSize=52&fontAlignY=38&desc=Algorithmics%20Seremban%202%20%7C%20Melaka&descSize=20&descAlignY=58&animation=fadeIn)

![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=ffdd54)
![Advent of Code](https://img.shields.io/badge/Advent%20of%20Code-2026-00cc66?style=for-the-badge&logo=adventofcode&logoColor=white)
![Stars](https://img.shields.io/badge/Stars-24%2F24-ffd700?style=for-the-badge)

Solutions for [Advent of Code 2026](https://adventofcode.com/2026) implemented in Python. For full puzzle descriptions and rules, see the official website at [adventofcode.com/2026](https://adventofcode.com/2026).

This repository contains my implementations for each puzzle day, sample-based test assertions, a shared execution runner, and documented solution approaches.

## Project Structure

```text
advent-of-code-2026/
├── inputs/
│   ├── d1_input.txt
│   ├── d2_input.txt
│   └── ...
├── solutions/
│   ├── __init__.py
│   ├── day01.py
│   ├── day02.py
│   └── ...
├── solve.py
├── main.py
└── README.md
```

## Quick Start

1. Add puzzle input files under `inputs/` (for example, `inputs/d1_input.txt`).

2. Install dependencies and run the solutions
    * Python 3
    * Dependencies: `numpy`, `scipy`

3. Run python file
```bash
pip install numpy scipy
python main.py
```

By default, each day executes sample tests before running its solvers and prints a formatted summary:

```text
[ Day 00 - Template              ] PASS  (   0.1 ms)
  A: <no input>
  B: <no input>
```

You can also invoke `run()` directly on a day instance:

```python
answer_a, answer_b = day.run(test=True, output=True)
```

| Parameter | Default | Description |
| --- | --- | --- |
| `test` | `True` | Runs `test_a()` and `test_b()` before executing the corresponding solver. |
| `output` | `True` | Prints test status and formatted Part A / Part B results. |

## Architecture & Runner (`Solve`)

Each puzzle day subclasses `Solve` and implements:

* `day` (`int`): Puzzle day number.
* `title` (`str`): Puzzle title.
* `data` (`@property`): Returns raw puzzle input text (typically via `self.load_input("inputs/d<N>_input.txt")`, which reads UTF-8 text and returns `""` if missing).
* `test_a()` / `test_b()`: Assertion checks against sample inputs.
* `solve_a(data)` / `solve_b(data)`: Solvers for Parts A and B returning the puzzle answers.

### Execution Behavior

`day.run(test=True, output=True)` evaluates Part A and Part B independently through `_run_part`:

1. **Tests:** When `test=True`, `test_fn()` runs first. If it raises `AssertionError`, `_run_part` skips `solve_fn` for that part and marks it as failed (without blocking the other part).
2. **Solvers:** If `solve_fn(data)` raises `NotImplementedError`, the runner records `<not implemented>` without treating it as a test failure.
3. **Output:** When `output=True`, prints the formatted summary line `[ Day <day> - <title> ]` with test/execution status and elapsed time, followed by `A:` and `B:` results.
4. **Return value:** Returns `(answer_a, answer_b)`.

Puzzle inputs are specific to individual Advent of Code accounts; add your own input files locally under `inputs/`.

## Puzzle Days (2026)

| Day | Title | Puzzle Link |
| --- | --- | --- |
| 01 | Dusty Shed | [https://adventofcode.com/2026/day/1](https://adventofcode.com/2026/day/1) |
| 02 | Fulminating Farmland | [https://adventofcode.com/2026/day/2](https://adventofcode.com/2026/day/2) |
| 03 | Foggy Forest | [https://adventofcode.com/2026/day/3](https://adventofcode.com/2026/day/3) |
| 04 | Perilous Pier | [https://adventofcode.com/2026/day/4](https://adventofcode.com/2026/day/4) |
| 05 | Rhythmic Factory | [https://adventofcode.com/2026/day/5](https://adventofcode.com/2026/day/5) |
| 06 | Obscured Airfield | [https://adventofcode.com/2026/day/6](https://adventofcode.com/2026/day/6) |
| 07 | Lava Flows | [https://adventofcode.com/2026/day/7](https://adventofcode.com/2026/day/7) |
| 08 | Word Pass | [https://adventofcode.com/2026/day/8](https://adventofcode.com/2026/day/8) |
| 09 | Peaceful Parlor | [https://adventofcode.com/2026/day/9](https://adventofcode.com/2026/day/9) |
| 10 | Icy Expanse | [https://adventofcode.com/2026/day/10](https://adventofcode.com/2026/day/10) |
| 11 | Sprawling Warehouse | [https://adventofcode.com/2026/day/11](https://adventofcode.com/2026/day/11) |
| 12 | Unfathomable Workshop | [https://adventofcode.com/2026/day/12](https://adventofcode.com/2026/day/12) |

## Adding a New Day

1. Create `solutions/dayXX.py` with a subclass of `Solve` and set `day` and `title`.
2. Implement `data`, `test_a`, `solve_a`, `test_b`, and `solve_b`.
3. Document the problem summary, solution approach, and time/space complexity in the class docstring.
4. Add the puzzle input file under `inputs/` and register the day class in `solutions/__init__.py` / `main.py`.

```python
class Day00(Solve):
    """Problem summary.

    Approach:
        Describe the algorithms and data structures used.

    Complexity:
        Time: O(...)
        Space: O(...)
    """

    day = 0
    title = "Template"

    @property
    def data(self) -> str:
        return self.load_input("inputs/d0_input.txt")

    def test_a(self) -> None:
        pass

    def solve_a(self, data: str) -> int:
        raise NotImplementedError

    def test_b(self) -> None:
        pass

    def solve_b(self, data: str) -> int:
        raise NotImplementedError
```

---

> **Disclaimer:** These are original solution implementations for Advent of Code 2026, shared for learning and portfolio demonstration. Per [Advent of Code's legal guidelines](https://adventofcode.com/2026/about), Advent of Code does not claim ownership or copyright over user-written solution code. *Advent of Code* is a registered trademark in the United States, and all puzzle descriptions, design elements, and concepts remain the property of Advent of Code (Copyright © 2015–2026 Advent of Code. All rights reserved).
