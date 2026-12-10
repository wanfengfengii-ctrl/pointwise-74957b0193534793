from dataclasses import dataclass


@dataclass(frozen=True)
class Reading:
    lanes: tuple

    def __post_init__(self):
        lanes = tuple(tuple(lane) for lane in self.lanes)
        if len(lanes) != 3 or any(len(lane) != 31 for lane in lanes):
            raise ValueError('sample shape')
        if any(type(x) is not int or not 0 <= x < 4096 for lane in lanes for x in lane):
            raise ValueError('ADC range')
        object.__setattr__(self, 'lanes', lanes)

    @property
    def span(self):
        return max(map(max, self.lanes)) - min(map(min, self.lanes))
