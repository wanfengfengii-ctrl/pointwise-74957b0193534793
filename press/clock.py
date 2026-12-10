class SlotClock:
    def __init__(self):
        self.number = 0
        self.cut = None

    def stop_samples(self):
        if self.cut is None:
            self.cut = self.number

    @property
    def tail(self):
        return self.cut is not None

    def require_slot(self):
        if self.tail and self.number >= self.cut + 4:
            raise ValueError('shift closed')

    def advance(self):
        self.require_slot()
        self.number += 1
