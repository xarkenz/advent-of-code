from utils import *

start_time: float = get_start_time()

def parse_button(text: str) -> Callable[[int], int]:
    if text == "oct":
        return lambda x: int(f"{x:o}")
    elif text == "bksp":
        return lambda x: x // 10
    elif text.startswith("*"):
        factor = int(text[1:])
        return lambda x: x * factor
    elif text.startswith("/"):
        factor = int(text[1:])
        return lambda x: x // factor
    elif "->" in text:
        old_digit = text[0]
        new_digit = text[-1]
        return lambda x: int(str(x).replace(old_digit, new_digit))
    else:
        digit = int(text)
        return lambda x: x * 10 + digit

buttons: list[Callable[[int], int]] = [parse_button(text) for text in get_input_text("day05.txt").strip().removeprefix("[").removesuffix("]").split("] [")]

reachable_numbers_p1: set[int] = {0}
for _ in range(3):
    reachable_numbers_p1.update(button(number) for number in reachable_numbers_p1.copy() for button in buttons)

# This naive approach is comparable in speed to the DFS alternative below, but probably isn't quite as scalable.

# old_numbers: set[int] = set()
# reachable_numbers_p2: set[int] = {0}
# while len(old_numbers) != len(reachable_numbers_p2):
#     old_numbers = reachable_numbers_p2.copy()
#     reachable_numbers_p2.update(filter(lambda x: x <= 9999, (button(number) for number in old_numbers for button in buttons)))

reachable_numbers_p2: set[int] = set()
to_visit: list[int] = [0]
while to_visit:
    number = to_visit.pop()
    if number in reachable_numbers_p2:
        continue
    reachable_numbers_p2.add(number)
    to_visit.extend(filter(lambda x: x <= 9999, (button(number) for button in buttons)))

print("[05p1] Sum of reachable after 3 buttons:", sum(reachable_numbers_p1))
print("[05p2] Sum of all reachable:", sum(reachable_numbers_p2))

print_time_elapsed(start_time)
