from TI.models import Fleet
from TI.parsing import parse_vs_arrays


def build_fleets(input_text: str) -> tuple[Fleet, Fleet]:
    left_counts, right_counts = parse_vs_arrays(input_text)
    return Fleet.from_counts(left_counts), Fleet.from_counts(right_counts)
