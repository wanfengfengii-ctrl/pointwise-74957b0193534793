from .channel import Channel
from .coupler import Coupler
from .line_meter import LineMeter
from .station import Station
from .transmitter import Transmitter


class Shift:
    def __init__(self, faults=None, sizes=(251,)):
        self.tx = Transmitter()
        self.rx = Station()
        self.line = Channel(faults)
        self.bus = Coupler(sizes)
        self.meter = LineMeter()

    def step(self, reading):
        slot = self.tx.clock.number
        emitted = self.tx.send(reading)
        arrived = self.line.transfer(slot, emitted)
        self.meter.observe(slot, emitted, arrived)
        return self.bus.drain(self.rx, arrived)

    def finish(self):
        self.tx.stop_samples()
        self.rx.stop_samples()
        for _ in range(4):
            yield self.step(None)
