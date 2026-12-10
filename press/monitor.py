from .packing import ZERO, pack_lane


class Monitor:
    def __init__(self, book):
        self.book = book
        self.frames = {}
        self.next_tick = 0

    def recover(self, tick):
        first = self.frames.get(tick + 1)
        second = self.frames.get(tick + 2)
        if first is None or second is None:
            return None
        previous = ZERO
        if tick:
            entry = self.book.lookup(tick - 1)
            if entry is None:
                return None
            previous = pack_lane(entry.original.lanes[2])
        middle = bytes(x ^ y for x, y in zip(first.review[1], previous))
        last = bytes(x ^ y for x, y in zip(second.review[1], first.lanes[1]))
        return first.review[0], middle, last

    def close(self, slot, cut, frame):
        self.frames[slot] = frame
        ready = []
        end = slot + 1 if cut is None else cut
        while self.next_tick < end:
            tick = self.next_tick
            received = self.frames.get(tick)
            lanes = received.lanes if received is not None else self.recover(tick)
            if lanes is None and slot < tick + 4:
                break
            if lanes is not None:
                ready.append(self.book.publish(tick, slot, lanes))
            self.frames.pop(tick, None)
            self.next_tick += 1
        return ready
