from utils import *

start_time: float = get_start_time()

input_lines: list[str] = get_input_lines("day08.txt")

password_seed: str = input_lines[0].removeprefix("Seed: ")
password_start: int = int(input_lines[1].removeprefix("Password start: ")) - 1
password_length: int = int(input_lines[2].removeprefix("Password length: "))

def compute_char(seed: str, index: int) -> str:
    while index >= len(seed):
        # There might be an easier way to do this computation but it works.
        step = (math.isqrt(8 * (index - len(seed) + 1)) - 1) // 2 + 1
        step_start = len(seed) + (step * (step - 1)) // 2
        index = (step - 1) * 2 - (index - step_start)
    return seed[index]

def compute_password(seed: str, start: int, length: int) -> str:
    return "".join(compute_char(seed, index) for index in range(start, start + length))

print("[08p1] Pass password word:", compute_password(password_seed, password_start, password_length))
print("[08p2] New pass password word:", compute_password(password_seed, password_start + 100000000000000, password_length))

print_time_elapsed(start_time)
