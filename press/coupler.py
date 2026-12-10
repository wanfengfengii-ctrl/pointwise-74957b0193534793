class Coupler:
    """Deliver one external slot using the configured fragment cadence."""

    def __init__(self, sizes):
        self.sizes = tuple(sizes)
        if not self.sizes or min(self.sizes) < 1:
            raise ValueError('fragment cadence')

    def drain(self, station, data):
        offset = 0
        part = 0
        while offset < len(data):
            width = self.sizes[part % len(self.sizes)]
            station.feed(data[offset:offset + width])
            offset += width
            part += 1
        return station.close()
