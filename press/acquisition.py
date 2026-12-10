from .readings import Reading


class ScanLatch:
    """The stroke contact latches 31 consecutive three-channel scans."""

    def __init__(self):
        self.scans = []

    def scan(self, values):
        values = tuple(values)
        if len(self.scans) == 31 or len(values) != 3:
            raise ValueError('scan count')
        if any(type(x) is not int or not 0 <= x < 4096 for x in values):
            raise ValueError('ADC range')
        self.scans.append(values)

    def latch(self):
        if len(self.scans) != 31:
            raise ValueError('stroke incomplete')
        reading = Reading(tuple(zip(*self.scans)))
        self.scans.clear()
        return reading
