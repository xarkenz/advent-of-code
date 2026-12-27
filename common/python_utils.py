from dataclasses import dataclass, field
from typing import *
from collections.abc import Callable
from collections import deque, defaultdict
import time
import heapq
import itertools
import enum
import math
from fractions import Fraction

# Generic type stuff because python

class SupportsComparison(Protocol):
    def __lt__(self, other: Any, /) -> bool: ...
    def __gt__(self, other: Any, /) -> bool: ...

T = TypeVar("T")
KT = TypeVar("KT")
VT = TypeVar("VT")
T_cmp = TypeVar("T_cmp", bound=SupportsComparison)

# Infrastructure Utilities

def get_start_time() -> float:
    return time.time()

def print_time_elapsed(start_time: float, label: str = "Time elapsed"):
    print(f"{label}: {(time.time() - start_time) * 1000:.3f} ms")

def get_input_text(filename: str) -> str:
    with open(f"../input/{filename}") as input_file:
        return input_file.read()

def get_input_lines(filename: str, *, strip: bool = True) -> list[str]:
    with open(f"../input/{filename}") as input_file:
        lines: list[str] = input_file.readlines()
        if strip:
            lines = [line.strip() for line in lines]
        while lines and not lines[-1]:
            lines.pop()
        return lines

def get_input_line_groups(filename: str, *, strip: bool = True) -> list[list[str]]:
    groups: list[list[str]] = [[]]
    for line in get_input_lines(filename, strip=strip):
        if line:
            groups[-1].append(line)
        elif groups[-1]:
            groups.append([])
    return groups

def get_input_tile_map(filename: str, filler_tile: str = " ") -> "TileMap[str]":
    tile_map: TileMap[str] = TileMap(filler_tile)
    for row, line in enumerate(get_input_lines(filename)):
        tile_map.put((row, 0), line)
    return tile_map

def get_input_tile_maps(filename: str, filler_tile: str = " ") -> list["TileMap[str]"]:
    tile_maps: list[TileMap[str]] = []
    for line_group in get_input_line_groups(filename):
        tile_map: TileMap[str] = TileMap(filler_tile)
        for row, line in enumerate(line_group):
            tile_map.put((row, 0), line)
        tile_maps.append(tile_map)
    return tile_maps

# Math Utilities

def gcd(a: int, b: int) -> int:
    while b > 0:
        (a, b) = (b, a % b)
    return a

def lcm(a: int, b: int) -> int:
    return a // gcd(a, b) * b

# Data Structures

def group_by_key(items: Iterable[tuple[KT, VT]]) -> dict[KT, list[VT]]:
    groups: dict[KT, list[VT]] = {}
    for key, value in items:
        groups.setdefault(key, []).append(value)
    return groups

# Basically just a wrapper around heapq methods for convenience
class MinHeap(Generic[T_cmp]):
    items: list[T_cmp]

    def __init__(self, items: Optional[list[T_cmp]] = None) -> None:
        if items is not None:
            heapq.heapify(items)
            self.items = items
        else:
            self.items = []

    def push(self, item: T_cmp) -> None:
        heapq.heappush(self.items, item)

    def pop(self) -> T_cmp:
        return heapq.heappop(self.items)

    def peek(self) -> T_cmp:
        return self.items[0]

    def __len__(self) -> int:
        return len(self.items)

    def __bool__(self) -> bool:
        return bool(self.items)

# Tile Map Utilities

PointLike: TypeAlias = Union["Point", tuple[int, int]]

@dataclass
class Point:
    row: int
    col: int

    def manhattan_distance_to(self, other: PointLike) -> int:
        return abs(self.row - other[0]) + abs(self.col - other[1])

    def rotate_90_cw(self) -> "Point":
        return Point(self.col, -self.row)

    def rotate_90_ccw(self) -> "Point":
        return Point(-self.col, self.row)

    def __getitem__(self, index: int) -> int:
        return [self.row, self.col].__getitem__(index)

    def __iter__(self) -> Iterator[int]:
        return [self.row, self.col].__iter__()

    def __add__(self, other: PointLike) -> "Point":
        return Point(self.row + other[0], self.col + other[1])

    def __sub__(self, other: PointLike) -> "Point":
        return Point(self.row - other[0], self.col - other[1])

    def __mul__(self, scalar: int) -> "Point":
        return Point(self.row * scalar, self.col * scalar)

    def __floordiv__(self, scalar: int) -> "Point":
        return Point(self.row // scalar, self.col // scalar)

    def __hash__(self) -> int:
        return (self.row, self.col).__hash__()

    def __repr__(self) -> str:
        return f"<{self.row}, {self.col}>"

class TileMapRow(Generic[T]):
    def __init__(self, row: int, filler_tile: T):
        self.filler_tile: T = filler_tile
        self.row: int = row
        self.tiles: list[T] = []
        self.first_col: int = 0

    def min_col(self) -> int:
        return self.first_col

    def max_col(self) -> int:
        return self.first_col + len(self.tiles) - 1

    def col_range(self) -> range:
        return range(self.first_col, self.first_col + len(self.tiles))

    def get(self, col: int) -> T:
        return self.tiles[col - self.first_col] if self.min_col() <= col <= self.max_col() else self.filler_tile

    def put(self, col: int, tiles: Sequence[T]):
        if len(self.tiles) == 0:
            self.first_col = col
            self.tiles.extend(tiles)
        elif len(tiles) > 0:
            index = col - self.first_col
            if index < 0:
                self.tiles[0:0] = (self.filler_tile for _ in range(-index))
                self.first_col = col
                index = 0
            elif index > len(self.tiles):
                self.tiles.extend(self.filler_tile for _ in range(index - len(self.tiles)))
            if len(tiles) == 1:
                if index == len(self.tiles):
                    self.tiles.append(tiles[0])
                else:
                    self.tiles[index] = tiles[0]
            else:
                end_index = min(len(self.tiles), index + len(tiles))
                self.tiles[index : end_index] = tiles

    def copy(self) -> "TileMapRow[T]":
        copy = TileMapRow(self.row, self.filler_tile)
        copy.tiles = self.tiles.copy()
        copy.first_col = self.first_col
        return copy

    def __iter__(self) -> Iterator[tuple[Point, T]]:
        return iter((Point(self.row, col), tile) for col, tile in zip(self.col_range(), self.tiles) if tile != self.filler_tile)

class TileMap(Generic[T]):
    def __init__(self, filler_tile: T):
        self.filler_tile: T = filler_tile
        self.rows: list[TileMapRow[T]] = []
        self.first_row: int = 0
        self.cached_min_col: int = 0
        self.cached_max_col: int = -1

    def min_row(self) -> int:
        return self.first_row

    def max_row(self) -> int:
        return self.first_row + len(self.rows) - 1

    def row_range(self) -> range:
        return range(self.min_row(), self.max_row() + 1)

    def min_col(self) -> int:
        return self.cached_min_col

    def max_col(self) -> int:
        return self.cached_max_col

    def col_range(self) -> range:
        return range(self.min_col(), self.max_col() + 1)

    def get(self, point: PointLike) -> T:
        row = point[0]
        col = point[1]
        return self.rows[row - self.min_row()].get(col) if self.min_row() <= row <= self.max_row() else self.filler_tile

    def put(self, point: PointLike, tiles: Sequence[T]):
        row = point[0]
        col = point[1]
        if not self.rows:
            self.rows.append(TileMapRow(row, self.filler_tile))
            self.first_row = row
        elif row > self.max_row():
            self.rows.extend(TileMapRow(self.max_row() + 1 + offset, self.filler_tile) for offset in range(row - self.max_row()))
        elif row < self.min_row():
            self.rows[0:0] = (TileMapRow(row + offset, self.filler_tile) for offset in range(self.min_row() - row))
            self.first_row = row
        row_obj = self.rows[row - self.min_row()]
        row_obj.put(col, tiles)
        self.cached_min_col = min(self.cached_min_col, row_obj.min_col())
        self.cached_max_col = max(self.cached_max_col, row_obj.max_col())

    def get_row(self, row: int) -> TileMapRow[T] | None:
        return self.rows[row - self.min_row()] if self.min_row() <= row <= self.max_row() else None

    def copy(self) -> "TileMap[T]":
        copy = TileMap(self.filler_tile)
        copy.rows = [row.copy() for row in self.rows]
        copy.first_row = self.first_row
        copy.cached_min_col = self.cached_min_col
        copy.cached_max_col = self.cached_max_col
        return copy

    def __iter__(self) -> Iterator[tuple[Point, T]]:
        return iter(item for row in self.rows for item in row)

    def __str__(self) -> str:
        return "\n".join("".join(str(tile_row.get(col)) for col in self.col_range()) for tile_row in self.rows)

@dataclass
class Interval:
    start: int
    end: int

    @classmethod
    def single_value(cls, value: int) -> "Interval":
        return cls(value, value + 1)

    def normalized(self) -> "Interval":
        return Interval(min(self.start, self.end), max(self.start, self.end))

    def __len__(self) -> int:
        return self.end - self.start

    def __contains__(self, value: int) -> bool:
        return self.start <= value < self.end

    def intersects(self, other: "Interval") -> bool:
        return self.start <= other.end and self.end >= other.start

    def merge(self, other: "Interval") -> "Interval | None":
        return Interval(min(self.start, other.start), max(self.end, other.end)) if self.intersects(other) else None

    def __add__(self, offset: int) -> "Interval":
        return Interval(self.start + offset, self.end + offset)

    def __str__(self) -> str:
        return f"[{self.start}, {self.end})"

    def __repr__(self) -> str:
        return f"[{self.start!r}, {self.end!r})"

class IntervalSet:
    def __init__(self, intervals: Iterable[Interval] = tuple()):
        self.intervals: list[Interval] = []
        for interval in intervals:
            self.insert(interval)

    def get_intervals(self) -> list[Interval]:
        return self.intervals

    def clear(self) -> None:
        self.intervals.clear()

    def copy(self) -> "IntervalSet":
        copy = IntervalSet()
        copy.intervals = self.intervals.copy()
        return copy

    def __contains__(self, value: int) -> bool:
        return any(value in interval for interval in self.intervals)

    def cardinality(self) -> int:
        return sum(len(interval) for interval in self.intervals)

    def with_offset(self, offset: int) -> "IntervalSet":
        copy = IntervalSet()
        copy.intervals = [interval + offset for interval in self.intervals]
        return copy

    def insert(self, interval: Interval) -> None:
        if len(interval) <= 0:
            return
        new_intervals: list[Interval] = []
        for existing_interval in self.intervals:
            merged = existing_interval.merge(interval)
            if merged is not None:
                interval = merged
            else:
                new_intervals.append(existing_interval)
        new_intervals.append(interval)
        self.intervals = new_intervals

    def splice(self, splice: Interval) -> "IntervalSet":
        if len(splice) <= 0:
            return IntervalSet()

        spliced_intervals: list[Interval] = []
        retained_intervals: list[Interval] = []

        for interval in self.intervals:
            if splice.start <= interval.start and interval.end <= splice.end:
                # Interval is fully contained within splice
                spliced_intervals.append(interval)
            elif interval.start <= splice.start and splice.end <= interval.end:
                # Interval fully contains splice
                spliced_intervals.append(splice)
                if splice.end < interval.end:
                    retained_intervals.append(Interval(splice.end, interval.end))
                if interval.start < splice.start:
                    retained_intervals.append(Interval(interval.start, splice.start))
            elif interval.start < splice.end and splice.end <= interval.end:
                # Interval starts inside splice and ends outside
                spliced_intervals.append(Interval(interval.start, splice.end))
                if splice.end < interval.end:
                    retained_intervals.append(Interval(splice.end, interval.end))
            elif interval.start <= splice.start and splice.start < interval.end:
                # Interval starts outside splice and ends inside
                spliced_intervals.append(Interval(splice.start, interval.end))
                if interval.start < splice.start:
                    retained_intervals.append(Interval(interval.start, splice.start))
            else:
                # Interval is unaffected by splice
                retained_intervals.append(interval)

        self.intervals = retained_intervals
        spliced_set = IntervalSet()
        spliced_set.intervals = spliced_intervals
        return spliced_set

    def unite(self, other: "IntervalSet") -> None:
        for interval in other.intervals:
            self.insert(interval)

    def intersect(self, other: "IntervalSet") -> None:
        intersected_intervals: list[Interval] = []
        for interval in other.intervals:
            intersected_intervals.extend(self.splice(interval).intervals)
        self.intervals = intersected_intervals

    def subtract(self, other: "IntervalSet") -> None:
        for interval in other.intervals:
            self.splice(interval)

    def __str__(self) -> str:
        return " U ".join(str(interval) for interval in self.intervals) if self.intervals else "{}"

    def __repr__(self) -> str:
        return " U ".join(repr(interval) for interval in self.intervals) if self.intervals else "{}"

def matrix_rref(matrix: list[list[Fraction]]) -> list[int]:
    independent_cols: list[int] = []
    for col in range(len(matrix[0])):
        target_row = len(independent_cols)
        if target_row >= len(matrix):
            break
        for row in range(target_row, len(matrix)):
            if matrix[row][col] == 0:
                continue
            matrix[row], matrix[target_row] = matrix[target_row], matrix[row]
            div_value = matrix[target_row][col]
            for div_col in range(len(matrix[target_row])):
                matrix[target_row][div_col] /= div_value
            for cancel_row in range(len(matrix)):
                if cancel_row == target_row or matrix[cancel_row][col] == 0:
                    continue
                mul_value = -matrix[cancel_row][col]
                for add_col in range(len(matrix[cancel_row])):
                    matrix[cancel_row][add_col] += matrix[target_row][add_col] * mul_value
            independent_cols.append(col)
            break
    return independent_cols

def convert_to_box_chars(string: str) -> str:
    return string.replace("|", "│").replace("-", "─").replace("F", "┌").replace("7", "┐").replace("L", "└").replace("J", "┘")
