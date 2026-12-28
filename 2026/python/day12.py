from utils import *

start_time: float = get_start_time()

@dataclass
class RoomLayout:
    name: str
    recursive: TileMap[str]
    mundane: TileMap[str]

room_layouts: dict[str, RoomLayout] = {}
for room_label, recursive, mundane in itertools.batched(get_input_tile_maps("day12.txt", "#"), 3):
    room_name = room_label.get((0, 6))
    room_layouts[room_name] = RoomLayout(room_name, recursive, mundane)

class Side(enum.Enum):
    WEST = 0
    NORTH = 1
    EAST = 2
    SOUTH = 3

flip_sides: list[Side] = [
    Side.EAST,
    Side.SOUTH,
    Side.WEST,
    Side.NORTH,
]
def flip_side(side: Side) -> Side:
    return flip_sides[side.value]

directions: list[Point] = [
    Point(0, -1),
    Point(-1, 0),
    Point(0, 1),
    Point(1, 0),
]
def side_direction(side: Side) -> Point:
    return directions[side.value]

@dataclass(frozen=True)
class Door:
    side: Side
    index: int

    def __repr__(self) -> str:
        return f"{self.side.name[0]}/{self.index}"

def detect_edge(grid: TileMap[str], pos: Point) -> Side | None:
    if pos.col <= grid.min_col():
        return Side.WEST
    elif pos.row <= grid.min_row():
        return Side.NORTH
    elif pos.col >= grid.max_col():
        return Side.EAST
    elif pos.row >= grid.max_row():
        return Side.SOUTH
    else:
        return None

current_paths: dict[str, dict[Door, list[tuple[Door, int]]]] = {}

# Figure out all the paths from door to door in the mundane room layouts.
# This will be our starting point.
for room_name, layout in room_layouts.items():
    current_paths[room_name] = {}
    mid_row = layout.mundane.max_row() // 2
    mid_col = layout.mundane.max_col() // 2
    for side, direction in zip(Side, directions):
        start_door = Door(side, 0)
        start_point = Point(
            mid_row * (direction.row + 1),
            mid_col * (direction.col + 1),
        )
        assert layout.mundane.get(start_point) == "."
        visited: set[Point] = {start_point}
        # Assume that entering the room is 1 step, and then we took another step
        # in order to skip over the door tile.
        frontier: deque[tuple[Point, int]] = deque([(start_point - direction, 2)])
        while frontier:
            pos, step_count = frontier.popleft()
            if pos in visited or layout.mundane.get(pos) != ".":
                continue
            visited.add(pos)
            edge_side = detect_edge(layout.mundane, pos)
            if edge_side is not None:
                current_paths[room_name].setdefault(start_door, []).append((Door(edge_side, 0), step_count))
            frontier.extend((pos + offset, step_count + 1) for offset in directions)

@dataclass(order=True)
class FrontierState:
    step_count: int
    point: Point = field(compare=False)
    door: Door = field(compare=False)

def get_expanded_paths(expand_room_name: str, expansion_level: int) -> dict[Door, list[tuple[Door, int]]]:
    recursive: TileMap[str] = room_layouts[expand_room_name].recursive
    expanded_paths: dict[Door, list[tuple[Door, int]]] = {}

    for side, direction in zip(Side, directions):
        vertical_edge = side in (Side.WEST, Side.EAST)
        row_iter: Iterable[int] = recursive.row_range() if vertical_edge else itertools.repeat(recursive.max_row() * ((direction.row + 1) // 2))
        col_iter: Iterable[int] = itertools.repeat(recursive.max_col() * ((direction.col + 1) // 2)) if vertical_edge else recursive.col_range()
        room_scale: int = (len(recursive.row_range()) if vertical_edge else len(recursive.col_range())) ** expansion_level
        for start_point in zip(row_iter, col_iter):
            start_point = Point(*start_point)
            for start_door in current_paths[recursive.get(start_point)]:
                if start_door.side != side:
                    continue
                expanded_start_door = Door(start_door.side, room_scale * (start_point.row if vertical_edge else start_point.col) + start_door.index)
                visited: set[tuple[Point, Door]] = set()
                frontier: MinHeap[FrontierState] = MinHeap([FrontierState(0, start_point, start_door)])
                while frontier:
                    state = frontier.pop()
                    state_key = (state.point, state.door)
                    if state_key in visited:
                        continue
                    visited.add(state_key)
                    room_name = recursive.get(state.point)
                    if room_name not in room_layouts:
                        end_side = detect_edge(recursive, state.point)
                        if end_side is None:
                            print(f"invalid room reference in {expand_room_name}: {room_name}")
                            exit()
                        expanded_end_door = Door(end_side, room_scale * (state.point.row if end_side in (Side.WEST, Side.EAST) else state.point.col) + state.door.index)
                        expanded_paths.setdefault(expanded_start_door, []).append((expanded_end_door, state.step_count))
                        continue
                    for door, step_count in current_paths[room_name].get(state.door, []):
                        frontier.push(FrontierState(
                            state.step_count + step_count,
                            state.point + side_direction(door.side),
                            Door(flip_side(door.side), door.index),
                        ))

    return expanded_paths

expansion_level: int = 0
for expansion_level in range(8):
    current_paths = {room_name: get_expanded_paths(room_name, expansion_level) for room_name in room_layouts}

top_level_paths = get_expanded_paths("T", expansion_level + 1)
# Subtract one step to account for our prior assumption that entering the first
# room costs one step.
top_level_fewest_steps: int = min(
    step_count
    for start_door, paths in top_level_paths.items()
    if start_door.side == Side.WEST
    for end_door, step_count in paths
    if end_door.side == Side.EAST
) - 1

print("[12p1] Fewest steps required:", top_level_fewest_steps)
print("[12p2] Deliver the supplies!")

print_time_elapsed(start_time)
