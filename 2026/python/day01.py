from utils import *

start_time: float = get_start_time()

container_ids: list[int] = [int(line) for line in get_input_lines("day01.txt")]

frequencies: dict[int, int] = {}
for container_id in container_ids:
    frequencies[container_id] = frequencies.get(container_id, 0) + 1
most_common = sorted(frequencies.items(), key=lambda x: x[1], reverse=True)

print("[01p1] Product of most common IDs:", most_common[0][0] * most_common[1][0] * most_common[2][0])
print("[01p2] Product of least common IDs:", most_common[-1][0] * most_common[-2][0] * most_common[-3][0])

print_time_elapsed(start_time)
