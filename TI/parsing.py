import ast
import re
from typing import List, Tuple


VS_RE = re.compile(r"\s+vs\s+", re.IGNORECASE)


def parse_vs_arrays(text: str) -> Tuple[List[int], List[int]]:
    """
    Parse input like:
      "[1,2,1,2,3,4,0] vs [1,2,1,0,0,0,0]"
    Returns: (left_counts, right_counts)
    """
    if not text or not isinstance(text, str):
        raise ValueError("Input must be a non-empty string.")

    parts = VS_RE.split(text.strip(), maxsplit=1)
    if len(parts) != 2:
        raise ValueError('Expected format: "[... ] vs [... ]"')

    left_raw, right_raw = parts

    try:
        left = ast.literal_eval(left_raw)
        right = ast.literal_eval(right_raw)
    except Exception as e:
        raise ValueError(f"Failed to parse arrays. Use Python-like lists, e.g. [1,2,3]. Error: {e}") from e

    if not isinstance(left, list) or not isinstance(right, list):
        raise ValueError("Both sides must be lists, e.g. [1,2,3] vs [4,5,6].")

    # Convert to ints strictly
    def to_int_list(arr):
        out = []
        for x in arr:
            if isinstance(x, bool):
                raise ValueError("Booleans are not valid counts.")
            if not isinstance(x, int):
                raise ValueError(f"All counts must be integers. Got {type(x).__name__}: {x}")
            out.append(x)
        return out

    return to_int_list(left), to_int_list(right)
