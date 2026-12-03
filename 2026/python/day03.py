from utils import *

start_time: float = get_start_time()

trees: set[Point] = set(pos for pos, tile in get_input_tile_map("day03.txt") if tile == "#")

num_aligned_squares: int = 0
num_rotated_squares: int = 0
for tree in trees:
    for other in trees:
        if other.col <= tree.col or other.row < tree.row:
            continue
        diff_row = other.col - tree.col
        diff_col = tree.row - other.row
        if Point(tree.row + diff_row, tree.col + diff_col) in trees and Point(other.row + diff_row, other.col + diff_col) in trees:
            num_rotated_squares += 1
            if tree.row == other.row:
                num_aligned_squares += 1

print("[03p1] Grid-aligned squares:", num_aligned_squares)
print("[03p2] Rotated squares:", num_rotated_squares)

print_time_elapsed(start_time)
