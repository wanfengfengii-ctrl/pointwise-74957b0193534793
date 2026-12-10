from .codec import LANES, MASKS, solve
from .packing import SIZE, ZERO


class Monitor:
    """Delivers good ticks at once and rebuilds missing ticks in place.

    A tick whose packet arrives intact is published at the end of its
    own slot, even while earlier ticks are still missing.  A tick whose
    packet is lost or rejected waits in ``missing`` and is solved from
    the review blocks of the following four slots.
    """

    def __init__(self, book):
        self.book = book
        self.frames = {}
        self.known = {}
        self.missing = set()

    def lanes_of(self, tick, cut):
        if tick < 0 or (cut is not None and tick >= cut):
            return (ZERO,) * LANES
        return self.known.get(tick)

    def recover(self, tick, slot, cut):
        frames = [f for f in range(tick + 1, min(tick + 4, slot) + 1)
                  if f in self.frames]
        referenced = {f - j for f in frames for j in range(1, 5)}
        pending = sorted(u for u in self.missing
                         if u != tick and u in referenced)
        unknowns = [(u, lane) for u in [tick] + pending
                    for lane in range(LANES)]
        index = {unknown: i for i, unknown in enumerate(unknowns)}
        equations = []
        for f in frames:
            frame = self.frames[f]
            for b in range(2):
                value = int.from_bytes(frame.review[b], 'little')
                mask = 0
                for j in range(1, 5):
                    tau = f - j
                    for lane in range(LANES):
                        if not MASKS[b][j - 1][lane]:
                            continue
                        key = (tau, lane)
                        if key in index:
                            mask |= 1 << index[key]
                        else:
                            lanes = self.lanes_of(tau, cut)
                            if lanes is None:
                                return None
                            value ^= int.from_bytes(lanes[lane], 'little')
                equations.append((mask, value))
        targets = [index[(tick, lane)] for lane in range(LANES)]
        solved = solve(equations, targets)
        if solved is None:
            return None
        return tuple(v.to_bytes(SIZE, 'little') for v in solved)

    def close(self, slot, cut, frame):
        end = slot + 1 if cut is None else cut
        ready = []
        if frame is not None:
            self.frames[slot] = frame
            self.known[slot] = frame.lanes
            if slot < end:
                ready.append(self.book.publish(slot, slot, frame.lanes))
        elif slot < end:
            self.missing.add(slot)
        for tick in sorted(self.missing):
            lanes = self.recover(tick, slot, cut)
            if lanes is not None:
                self.missing.discard(tick)
                self.known[tick] = lanes
                ready.append(self.book.publish(tick, slot, lanes))
            elif slot >= tick + 4:
                self.missing.discard(tick)
        floor = (min(self.missing) if self.missing else slot + 1) - 4
        for store in (self.frames, self.known):
            for tau in [t for t in store if t < floor]:
                del store[tau]
        return ready
