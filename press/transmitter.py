from .clock import SlotClock
from .head import Head
from .packing import pack_lane, ZERO


class Transmitter:
    def __init__(self):
        self.clock = SlotClock()
        self.head = Head()

    def stop_samples(self):
        self.clock.stop_samples()

    def send(self, reading=None):
        self.clock.require_slot()
        if self.clock.tail != (reading is None):
            raise ValueError('sample contact')
        lanes = (ZERO,) * 3 if reading is None else tuple(map(pack_lane, reading.lanes))
        slot = self.clock.number
        frame = self.head.emit(slot, lanes)
        packet = frame.wire(slot, self.clock.tail)
        self.clock.advance()
        return packet
