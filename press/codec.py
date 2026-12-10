"""Review-block erasure code for the PL12 link.

Each frame carries two 47-byte review blocks so that a lost or
rejected packet can be rebuilt from later packets on the one-way
line.  Block ``b`` of the frame sent for tick ``u`` is the XOR of
selected lanes of ticks ``u-1 .. u-4``; ``MASKS[b][j-1]`` selects the
lanes of tick ``u-j``.  The mask table guarantees that whenever no
five consecutive slots lose more than two packets, every missing tick
can be solved from the frames of the following four slots.
"""
from .packing import SIZE, ZERO

LANES = 3
MASKS = (
    ((1, 0, 0), (0, 1, 0), (1, 0, 0), (1, 1, 0)),
    ((0, 1, 0), (0, 0, 1), (0, 0, 1), (0, 1, 1)),
)


def review_blocks(history):
    """Review blocks for a frame, from the lanes of the previous ticks.

    ``history`` holds the packed lanes of earlier ticks, most recent
    last; entries before the first tick read as zero.
    """
    blocks = [0, 0]
    for j in range(1, 5):
        lanes = history[-j] if j <= len(history) else (ZERO,) * LANES
        for b in range(2):
            mask = MASKS[b][j - 1]
            for lane in range(LANES):
                if mask[lane]:
                    blocks[b] ^= int.from_bytes(lanes[lane], 'little')
    return tuple(block.to_bytes(SIZE, 'little') for block in blocks)


def solve(equations, targets):
    """Solve XOR equations for the target unknowns.

    ``equations`` holds ``(mask, value)`` pairs over block unknowns:
    bit ``i`` of ``mask`` selects unknown ``i`` and ``value`` is the
    right-hand side as an integer.  Returns the solved values for the
    ``targets`` bit indices, or ``None`` when underdetermined.
    """
    pivots = {}
    for mask, value in equations:
        while mask:
            bit = mask & -mask
            if bit not in pivots:
                pivots[bit] = (mask, value)
                break
            mask ^= pivots[bit][0]
            value ^= pivots[bit][1]
    solved = []
    for target in targets:
        mask, value = 1 << target, 0
        while mask:
            bit = mask & -mask
            if bit not in pivots:
                return None
            mask ^= pivots[bit][0]
            value ^= pivots[bit][1]
        solved.append(value)
    return solved
