from utils import *

start_time: float = get_start_time()

light_connections: dict[int, list[int]] = {}
for line in get_input_lines("day06.txt"):
    light_id, rest = line.split("-")
    adjacent_ids = [int(adjacent_id) for adjacent_id in rest.split(",")]
    light_connections[int(light_id)] = adjacent_ids

# Treat connections as bidirectional.
for light_id, adjacent_ids in light_connections.copy().items():
    for adjacent_id in adjacent_ids:
        adjacent_adjacent_ids = light_connections.setdefault(adjacent_id, [])
        if light_id not in adjacent_adjacent_ids:
            adjacent_adjacent_ids.append(light_id)

start_corner_id: int = next(light_id for light_id, adjacent_ids in light_connections.items() if len(adjacent_ids) == 2)
light_positions: dict[int, Point] = {start_corner_id: Point(0, 0)}

# Untangle the first row by following a string of lights with degree 3.
prev_id: int = start_corner_id
while True:
    next_id: int | None = next((adjacent_id for adjacent_id in light_connections[prev_id] if adjacent_id not in light_positions and len(light_connections[adjacent_id]) in (2, 3)), None)
    if next_id is None:
        break
    light_positions[next_id] = light_positions[prev_id] + Point(0, 1)
    prev_id = next_id
    if len(light_connections[next_id]) == 2:
        break

# Untangle the rest of the grid row by row via BFS.
edges_to_untangle: deque[tuple[int, int]] = deque((light_id, adjacent_id) for light_id in light_positions for adjacent_id in light_connections[light_id])
while edges_to_untangle:
    prev_id, next_id = edges_to_untangle.popleft()
    if next_id in light_positions:
        continue
    light_positions[next_id] = light_positions[prev_id] + Point(1, 0)
    edges_to_untangle.extend((next_id, next_next_id) for next_next_id in light_connections[next_id])

row_count: int = max(pos.row for pos in light_positions.values()) + 1
col_count: int = max(pos.col for pos in light_positions.values()) + 1
light_grid: dict[Point, int] = dict((pos, light_id) for light_id, pos in light_positions.items())

@dataclass
class Matrix:
    m11: int
    m12: int
    m21: int
    m22: int

def matrix_point_mul(matrix: Matrix, point: Point) -> Point:
    return Point(
        matrix.m11 * point.row + matrix.m12 * point.col,
        matrix.m21 * point.row + matrix.m22 * point.col,
    )

base_0: Point = light_positions[1]
base_u: Point = light_positions[2] - base_0
base_v: Point = light_positions[3] - base_0
target_0: Point = Point(47, 30)
target_u: Point = Point(29, 59) - target_0
target_v: Point = Point(56, 35) - target_0

base_matrix: Matrix = Matrix(base_u.row, base_v.row, base_u.col, base_v.col)
target_matrix: Matrix = Matrix(target_u.row, target_v.row, target_u.col, target_v.col)

base_matrix_inv: Matrix = Matrix(base_matrix.m22, -base_matrix.m12, -base_matrix.m21, base_matrix.m11)
base_matrix_inv_div: int = base_matrix.m11 * base_matrix.m22 - base_matrix.m12 * base_matrix.m21

pos_2026: Point = light_positions[2026] - base_0
pos_2026 = matrix_point_mul(base_matrix_inv, pos_2026)
pos_2026 = matrix_point_mul(target_matrix, pos_2026)
if pos_2026.row % base_matrix_inv_div != 0 or pos_2026.col % base_matrix_inv_div != 0:
    print("math does not in fact work out")
pos_2026 = target_0 + pos_2026 // base_matrix_inv_div

print("[06p1] Middle light ID:", light_grid[Point(row_count // 2, col_count // 2)])
print("[06p2] Coordinates of ID 2026:", f"{pos_2026.row},{pos_2026.col}")

print_time_elapsed(start_time)
