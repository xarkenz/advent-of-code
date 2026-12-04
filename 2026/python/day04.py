from utils import *

start_time: float = get_start_time()

barcodes: list[str] = get_input_lines("day04.txt")

def barcode_instructions(barcode: str) -> int:
    for sequence_len in range(1, len(barcode)):
        sequence: list[str | None] = [None] * sequence_len
        for index, color in enumerate(barcode):
            if color == "?":
                continue
            existing = sequence[index % sequence_len]
            if existing is not None and existing != color:
                break
            sequence[index % sequence_len] = color
        else:
            return sequence_len
    return len(barcode)

print("[04p1] Total required instructions:", sum(barcode_instructions(barcode) for barcode in barcodes))
print("[04p2] Combined barcode instructions:", barcode_instructions("".join(barcodes)))

print_time_elapsed(start_time)
