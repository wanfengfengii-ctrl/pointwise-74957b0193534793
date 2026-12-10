from dataclasses import dataclass
from .packing import unpack_lane
from .readings import Reading


@dataclass(frozen=True)
class Delivery:
    tick: int
    at: int
    original: Reading

    @property
    def span(self):
        return self.original.span


class ReviewBook:
    def __init__(self):
        self.entries = {}

    def publish(self, tick, at, lanes):
        original = Reading(tuple(map(unpack_lane, lanes)))
        if tick in self.entries:
            raise RuntimeError('duplicate delivery')
        entry = Delivery(tick, at, original)
        self.entries[tick] = entry
        return entry

    def lookup(self, tick):
        return self.entries.get(tick)
