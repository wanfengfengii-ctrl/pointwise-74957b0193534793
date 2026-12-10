from .panel import Panel
from .shift import Shift


class Session:
    """Operator contact stream and reviewer access for one trial."""

    def __init__(self, faults=None, sizes=(251,)):
        self.shift = Shift(faults, sizes)
        self.panel = Panel()

    def run(self, source):
        for reading in source:
            close = self.shift.step(reading)
            self.panel.contact(close)
            yield close
        for close in self.shift.finish():
            self.panel.contact(close)
            yield close

    def original(self, tick):
        return self.shift.rx.book.lookup(tick)
