from utils import *

start_time: float = get_start_time()

@dataclass
class Absolute:
    name: str
    point: Point

@dataclass
class Relative:
    name: str
    base: str
    offset: Point

@dataclass
class Between:
    name: str
    base_1: str
    base_2: str

Instruction = Absolute | Relative | Between

def parse_instruction(text: str) -> Instruction:
    name, text = text.split(" ", 1)
    text = text.removeprefix("is ")
    if text.startswith("a"):
        return Absolute(name, Point(*map(int, text.removeprefix("at ").split(","))))
    elif text.startswith("b"):
        return Between(name, *text.removeprefix("between ").split(" and "))
    else:
        text, base = text.split(" from ")
        return Relative(name, base, Point(*map(int, text.removeprefix("at ").split(","))))

all_instructions: list[Instruction] = [parse_instruction(line) for line in get_input_lines("day07.txt")]

location_instructions: dict[str, list[Instruction]] = group_by_key((instruction.name, instruction) for instruction in all_instructions)
location_users: dict[str, list[Instruction]] = {instruction.name: [] for instruction in all_instructions}

for instruction in all_instructions:
    if isinstance(instruction, Relative):
        location_instructions.setdefault(instruction.base, [])
        location_users.setdefault(instruction.base, []).append(instruction)
    elif isinstance(instruction, Between):
        location_instructions.setdefault(instruction.base_1, [])
        location_instructions.setdefault(instruction.base_2, [])
        location_users.setdefault(instruction.base_1, []).append(instruction)
        location_users.setdefault(instruction.base_2, []).append(instruction)

known_coords_p1: dict[str, Point] = {}
def find_coords_p1(name: str) -> Point | None:
    if name in known_coords_p1:
        return known_coords_p1[name]

    for instruction in location_instructions[name]:
        if isinstance(instruction, Absolute):
            coords = instruction.point
        elif isinstance(instruction, Relative):
            base = find_coords_p1(instruction.base)
            if base is None:
                continue
            coords = base + instruction.offset
        elif isinstance(instruction, Between):
            base_1 = find_coords_p1(instruction.base_1)
            base_2 = find_coords_p1(instruction.base_2)
            if base_1 is None or base_2 is None:
                continue
            coords = (base_1 + base_2) // 2
        else:
            raise Exception("uh oh!")
        known_coords_p1[name] = coords
        return coords
    print(f"gave up on {name}")
    return None

def follow_collinear_chain(root_0: str, root_1: str) -> tuple[list[Between], dict[str, int]]:
    betweens: list[Between] = []
    collinear: dict[str, int] = {root_0: 0, root_1: 1}
    while True:
        prev_len = len(collinear)
        for root in list(collinear):
            for instruction in itertools.chain(location_instructions[root], location_users[root]):
                if not isinstance(instruction, Between):
                    continue
                midpoint_known = instruction.name in collinear
                base_1_known = instruction.base_1 in collinear
                base_2_known = instruction.base_2 in collinear
                if midpoint_known and base_1_known != base_2_known:
                    # One base and midpoint collinear => other base collinear.
                    known_base, unknown_base = (instruction.base_1, instruction.base_2) if base_1_known else (instruction.base_2, instruction.base_1)
                    collinear[unknown_base] = collinear[instruction.name] * 2 - collinear[known_base]
                    betweens.append(instruction)
                elif not midpoint_known and base_1_known and base_2_known:
                    # Both bases collinear => midpoint collinear.
                    midpoint_distance, rescale = divmod(collinear[instruction.base_1] + collinear[instruction.base_2], 2)
                    collinear[instruction.name] = midpoint_distance
                    betweens.append(instruction)
                    if rescale:
                        for key in collinear:
                            collinear[key] *= 2
                        collinear[instruction.name] += 1
        if len(collinear) == prev_len:
            return betweens, collinear

collinear_chains: list[dict[str, int]] = []
between_chain_indices: dict[int, int] = {}
for instruction in all_instructions:
    if not isinstance(instruction, Between) or id(instruction) in between_chain_indices:
        continue
    betweens, collinear = follow_collinear_chain(instruction.base_1, instruction.base_2)
    index = len(collinear_chains)
    collinear_chains.append(collinear)
    for between in betweens:
        if id(between) in between_chain_indices:
            print("oh no")
        between_chain_indices[id(between)] = index

alias_classes: list[set[str]] = []
location_alias_indices: dict[str, int] = {}
for chain in collinear_chains:
    for location_1, distance_1 in chain.items():
        for location_2, distance_2 in chain.items():
            if location_1 == location_2 or distance_1 != distance_2:
                continue
            index_1 = location_alias_indices.get(location_1)
            index_2 = location_alias_indices.get(location_2)
            if index_1 is not None and index_2 is not None:
                if index_1 == index_2:
                    continue
                for location in alias_classes[index_2]:
                    location_alias_indices[location] = index_1
                alias_classes[index_1].update(alias_classes[index_2])
                alias_classes[index_2] = set()
                continue
            elif (index_1 is None) != (index_2 is None):
                index = index_2 if index_1 is None else index_1
                assert index is not None
                alias_classes[index].update((location_1, location_2))
            else:
                index = len(alias_classes)
                alias_classes.append({location_1, location_2})
            location_alias_indices[location_1] = index
            location_alias_indices[location_2] = index

known_coords: dict[str, Point] = {}
while "X" not in known_coords:
    prev_len = len(known_coords)
    for instruction in all_instructions:
        if instruction.name in known_coords:
            if isinstance(instruction, Between) and (instruction.base_1 in known_coords) != (instruction.base_2 in known_coords):
                known_base, unknown_base = (instruction.base_1, instruction.base_2) if instruction.base_1 in known_coords else (instruction.base_2, instruction.base_1)
                known_coords[unknown_base] = known_coords[instruction.name] * 2 - known_coords[known_base]
            elif isinstance(instruction, Relative) and instruction.base not in known_coords:
                known_coords[instruction.base] = known_coords[instruction.name] - instruction.offset
            continue
        elif isinstance(instruction, Absolute):
            coords = instruction.point
        elif isinstance(instruction, Relative):
            if instruction.base not in known_coords:
                continue
            coords = known_coords[instruction.base] + instruction.offset
        elif isinstance(instruction, Between):
            if instruction.base_1 not in known_coords or instruction.base_2 not in known_coords:
                continue
            coords = (known_coords[instruction.base_1] + known_coords[instruction.base_2]) // 2
            pass
        else:
            raise Exception("uh oh!")
        known_coords[instruction.name] = coords
    for chain in collinear_chains:
        known_roots = (location for location in chain if location in known_coords)
        root_1 = next(known_roots, None)
        root_2 = next(known_roots, None)
        if root_1 is None or root_2 is None:
            continue
        distance_1 = chain[root_1]
        distance_2 = chain[root_2]
        if distance_1 == distance_2:
            continue # Handled by alias classes
        coords_1 = known_coords[root_1]
        coords_2 = known_coords[root_2]
        for location, distance in chain.items():
            if location in known_coords:
                continue
            known_coords[location] = coords_1 + ((coords_2 - coords_1) * (distance - distance_1)) // (distance_2 - distance_1)
    for alias_class in alias_classes:
        known = next((location for location in alias_class if location in known_coords), None)
        if known is None:
            continue
        coords = known_coords[known]
        for location in alias_class:
            known_coords[location] = coords
    if len(known_coords) == prev_len:
        print(f"Discovered coordinates of {prev_len} locations")
        print(known_coords.keys())
        exit()

def format_coords(coords: Point | None) -> str:
    return "unknown" if coords is None else f"{coords.row},{coords.col}"

print("[07p1] Shovel coordinates:", format_coords(find_coords_p1("SHOVEL")))
print("[07p2] X coordinates:", format_coords(known_coords["X"]))

print_time_elapsed(start_time)
