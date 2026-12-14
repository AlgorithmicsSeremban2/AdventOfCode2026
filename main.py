from solutions.day00 import Day00
from solutions.day01 import Day01
from solutions.day02 import Day02
from solutions.day03 import Day03
from solutions.day04 import Day04
from solutions.day05 import Day05
from solutions.day06 import Day06
from solutions.day07 import Day07
from solutions.day08 import Day08
from solutions.day09 import Day09
from solutions.day10 import Day10
from solutions.day11 import Day11
from solutions.day12 import Day12

DAYS = [
    Day00,
    Day01,
    Day02,
    Day03,
    Day04,
    Day05,
    Day06,
    Day07,
    Day08,
    Day09,
    Day10,
    Day11,
    Day12,
]

def main(test: bool = True, output: bool = True) -> None:
    title_width = max(len(day_cls.title) for day_cls in DAYS)
    for day_cls in DAYS:
        solver = day_cls()
        solver.TITLE_WIDTH = title_width
        solver.run(test=test, output=output)

if __name__ == "__main__":
    main(output=False)
