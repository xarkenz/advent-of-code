from utils import *

start_time: float = get_start_time()

program: str = get_input_text("day02.txt").strip()

distance: int = 0
for color in program:
    distance += ("roygbv".index(color) - (distance % 6) + 5) % 6 + 1

print("[02p1] Robot distance:", distance)
print("[02p2] Max robot distance", len(program) * 6 - 5)

print_time_elapsed(start_time)
