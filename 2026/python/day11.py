from utils import *

start_time: float = get_start_time()

@dataclass
class Condition:
    is_less_than: bool
    threshold: int

    def is_satisfied(self, value: int) -> bool:
        return value < self.threshold if self.is_less_than else value > self.threshold

@dataclass
class Instruction:
    is_subtract: bool
    operand: int
    condition: Condition | None = None

    def execute(self, accumulator: int) -> int:
        if self.condition is None or self.condition.is_satisfied(accumulator):
            return self.operand - accumulator if self.is_subtract else accumulator + self.operand
        return accumulator

    def reverse_operation(self, accumulator: int) -> int:
        return self.operand - accumulator if self.is_subtract else accumulator - self.operand

def parse_instruction(line: str) -> Instruction:
    line = line.removeprefix("acc = ")
    if " - " in line:
        operand, line = line.split(" - acc", maxsplit=1)
        is_subtract = True
    else:
        line = line.removeprefix("acc + ")
        split = line.index(" ") if " " in line else len(line)
        operand, line = line[:split], line[split:]
        is_subtract = False
    instruction = Instruction(is_subtract, int(operand))
    if "if" in line:
        instruction.condition = Condition("<" in line, int(line[10:]))
    return instruction

all_instructions: list[Instruction] = [parse_instruction(line) for line in get_input_lines("day11.txt")]

accumulator: int = 2026
for instruction in all_instructions:
    accumulator = instruction.execute(accumulator)

accumulators: set[int] = {2026}
for instruction in reversed(all_instructions):
    reversed_operations = (instruction.reverse_operation(accumulator) for accumulator in accumulators)
    if instruction.condition is None:
        accumulators = set(reversed_operations)
    else:
        accumulators = ({accumulator for accumulator in accumulators if not instruction.condition.is_satisfied(accumulator)}
            | {value for value in reversed_operations if instruction.condition.is_satisfied(value)})

print("[11p1] Pi location ID:", accumulator)
print("[11p2] Location IDs producing 2026:", len(accumulators))

print_time_elapsed(start_time)
