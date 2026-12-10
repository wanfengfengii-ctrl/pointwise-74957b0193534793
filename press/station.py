from dataclasses import dataclass
from .clock import SlotClock
from .inlet import Inlet
from .monitor import Monitor
from .review import ReviewBook


@dataclass(frozen=True)
class Close:
    slot: int
    status: str
    received: int
    deliveries: tuple


class Station:
    def __init__(self):
        self.clock = SlotClock()
        self.inlet = Inlet()
        self.book = ReviewBook()
        self.monitor = Monitor(self.book)

    def stop_samples(self):
        self.clock.stop_samples()

    def feed(self, chunk):
        self.clock.require_slot()
        self.inlet.feed(chunk)

    def close(self):
        self.clock.require_slot()
        slot = self.clock.number
        received = self.inlet.received
        status, frame = self.inlet.finish(slot, self.clock.tail)
        deliveries = self.monitor.close(slot, self.clock.cut, frame)
        self.clock.advance()
        return Close(slot, status, received, tuple(deliveries))
