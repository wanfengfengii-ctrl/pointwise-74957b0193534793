from .codec import review_blocks
from .frame import Frame


class Head:
    """Builds frames; each carries review blocks over the previous ticks."""

    def __init__(self):
        self.history = []

    def emit(self, slot, lanes):
        frame = Frame(lanes, review_blocks(self.history))
        self.history.append(lanes)
        del self.history[:-4]
        return frame
