from utils import *

start_time: float = get_start_time()

directions: list[Point] = [
    Point(1, 0), # down
    Point(0, 1), # right
    Point(-1, 0), # up
    Point(0, -1), # left
]

@dataclass
class PathNode:
    point: Point
    parent: "PathNode | None"
    children: list["PathNode"]
    is_shelter: bool

def parse_tile_map(tile_map: TileMap[str]) -> list[PathNode]:
    # One robot per sector, always at the top left.
    robot_row = tile_map.get_row(1)
    if robot_row is None:
        print("failed to find robots")
        exit()
    sector_count = sum(tile == "@" for _, tile in robot_row)
    sector_width = (tile_map.max_col() - tile_map.min_col()) // sector_count
    sectors: list[PathNode] = []
    for start_col in range(1, tile_map.max_col(), sector_width):
        root_point = Point(1, start_col)
        root = PathNode(root_point, None, [], False)
        assert tile_map.get(root_point) == "@"
        def visit_node(node: PathNode) -> None:
            for direction in directions:
                if tile_map.get(node.point + direction) == "#":
                    continue
                child_point = node.point + direction + direction
                if node.parent is not None and child_point == node.parent.point:
                    continue
                child = PathNode(child_point, node, [], tile_map.get(child_point) == "S")
                node.children.append(child)
                visit_node(child)
        visit_node(root)
        sectors.append(root)
    return sectors

serial_product: int = 1
broadcast_product: int = 1
for tile_map in get_input_tile_maps("day10.txt", "#"):
    robot_starts: list[PathNode] = parse_tile_map(tile_map)

    region_sum: int = 0
    for robot_start in robot_starts:
        def find_shelter_depth(node: PathNode, depth: int = 0) -> int | None:
            if node.is_shelter:
                return depth
            for child in node.children:
                result = find_shelter_depth(child, depth + 1)
                if result is not None:
                    return result
        shelter_depth = find_shelter_depth(robot_start)
        if shelter_depth is None:
            print("missing shelter")
            exit()
        region_sum += shelter_depth * 2
    serial_product *= region_sum

    visited_states: set[tuple[Point, ...]] = set()
    frontier: deque[tuple[tuple[Point, ...], int]] = deque()
    frontier.append((tuple(node.point for node in robot_starts), 0))
    while frontier:
        state, distance = frontier.popleft()
        if state in visited_states:
            continue
        elif all(tile_map.get(robot) == "S" for robot in state):
            broadcast_product *= distance
            print("found", distance)
            break
        visited_states.add(state)
        frontier.extend((tuple(
            (robot + direction if tile_map.get(robot + direction) != "#" else robot)
            for robot in state
        ), distance + 1) for direction in directions)

print("[10p1] Product of instructions per region:", serial_product)
print("[10p2] Product of broadcast mode instructions per region:", broadcast_product)

print_time_elapsed(start_time)
