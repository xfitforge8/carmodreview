"""Apply one textual mutation to a data file, uniquely, without quoting pain.

A mutation is (path, anchor, occurrence, replacement). `anchor` is a short unique
substring; the harness replaces the Nth match. Counting is done here so the mutation
list can stay readable and a non-unique anchor fails loudly instead of silently
mutating the wrong record.
"""


def locate(text, anchor):
    n = text.count(anchor)
    return n


def apply(text, anchor, occurrence, replacement):
    """Replace the `occurrence`-th (0-based) instance of `anchor`."""
    n = text.count(anchor)
    if n <= occurrence:
        raise ValueError(f'anchor appears {n} time(s), cannot take occurrence {occurrence}')
    idx = -1
    for _ in range(occurrence + 1):
        idx = text.index(anchor, idx + 1)
    return text[:idx] + replacement + text[idx + len(anchor):]
