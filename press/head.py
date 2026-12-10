from .frame import Frame
from .packing import ZERO


class Head:
    def __init__(self):
        self.previous = (ZERO,) * 3
        self.older_last = ZERO

    def emit(self, slot, lanes):
        blended = bytes(a ^ b for a, b in zip(self.previous[1], self.older_last))
        review = (self.previous[0], blended)
        self.older_last = self.previous[2]
        self.previous = lanes
        return Frame(lanes, review)
