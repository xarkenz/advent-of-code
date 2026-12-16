from utils import *

start_time: float = get_start_time()

directions: list[Point] = [
    Point(1, 0), # down
    Point(0, 1), # right
    Point(-1, 0), # up
    Point(0, -1), # left
]
all_trace_types: str = "|-F7LJ"
connectors: list[str] = [
    "|F7",
    "-FL",
    "|LJ",
    "-7J",
]
flip_connectors: list[str] = [connectors[2], connectors[3], connectors[0], connectors[1]]
blockers: list[str] = [
    "#-LJ",
    "#|7J",
    "#-F7",
    "#|FL",
]
flip_blockers: list[str] = [blockers[2], blockers[3], blockers[0], blockers[1]]
trace_from_connections: dict[tuple[bool, ...], str] = {
    (True, False, True, False): "|",
    (False, True, False, True): "-",
    (True, True, False, False): "F",
    (True, False, False, True): "7",
    (False, True, True, False): "L",
    (False, False, True, True): "J",
}

mainboard: TileMap[str] = get_input_tile_map("day09.txt", "#")

def microseconds_to_print(board: TileMap[str]) -> int:
    trace_print_times: dict[str, int] = {
        "|": 2,
        "-": 3,
        "F": 5,
        "7": 7,
        "L": 11,
        "J": 13,
    }
    return sum(trace_print_times.get(trace, 0) * (1 + pos.row + 1000 * pos.col) for pos, trace in board)

def fill_simple_traces(board: TileMap[str]) -> bool:
    changed: bool = True
    while changed:
        changed = False
        for pos, current_trace in board:
            if current_trace != ".":
                continue
            adjacent = [board.get(pos + direction) for direction in directions]
            adjacent_blocked = [trace in block for trace, block in zip(adjacent, flip_blockers)]
            blocked_count = sum(adjacent_blocked)
            adjacent_required = [trace in require for trace, require in zip(adjacent, flip_connectors)]
            required_count = sum(adjacent_required)
            if blocked_count > 2 or required_count > 2:
                return False
            elif blocked_count == 2:
                trace = trace_from_connections[tuple(not blocked for blocked in adjacent_blocked)]
                board.put(pos, trace)
                changed = True
            elif required_count == 2:
                trace = trace_from_connections[tuple(adjacent_required)]
                board.put(pos, trace)
                changed = True
    return True

if not fill_simple_traces(mainboard):
    print("invalid input p1")
    exit()
partial_us: int = microseconds_to_print(mainboard)

# This is wrong and slow
def fill_all_traces(board: TileMap[str]) -> TileMap[str] | None:
    if not fill_simple_traces(board):
        return None
    test_pos = next((pos for pos, tile in board if tile == "."), None)
    if test_pos is None:
        return board
    adjacent = [board.get(test_pos + direction) for direction in directions]
    adjacent_blocked = [trace in block for trace, block in zip(adjacent, flip_blockers)]
    adjacent_required = [trace in require for trace, require in zip(adjacent, flip_connectors)]
    possible_traces = [trace for connect, trace in trace_from_connections.items() if all((not (b and c) and not (r and not c)) for b, r, c in zip(adjacent_blocked, adjacent_required, connect))]
    for test_trace in possible_traces:
        test_board = board.copy()
        test_board.put(test_pos, test_trace)
        filled_board = fill_all_traces(test_board)
        if filled_board is not None:
            return filled_board
    return None

filled_board = fill_all_traces(mainboard)
if filled_board is None:
    print("invalid input p2")
    exit()
filled_us: int = microseconds_to_print(filled_board)

print(convert_to_box_chars(str(filled_board)))

print("[09p1] Microseconds for partial mainboard:", partial_us)
print("[09p2] Microseconds for filled mainboard:", filled_us)

print_time_elapsed(start_time)
