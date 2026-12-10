from dataclasses import dataclass
from zlib import crc32
from .header import WIDTH, header, inspect
from .packing import SIZE, ZERO, unpack_lane


@dataclass(frozen=True)
class Frame:
    lanes: tuple
    review: tuple

    def wire(self, slot, tail):
        raw = header(slot, tail) + b''.join(self.lanes + self.review)
        if len(raw) != WIDTH - 4:
            raise ValueError('payload width')
        return raw + crc32(raw).to_bytes(4, 'little')

    @classmethod
    def read(cls, raw, slot, tail):
        if len(raw) != WIDTH:
            raise ValueError('length')
        inspect(raw, slot, tail)
        if crc32(raw[:-4]) != int.from_bytes(raw[-4:], 'little'):
            raise ValueError('checksum')
        parts = tuple(raw[i:i + SIZE] for i in range(12, WIDTH - 4, SIZE))
        for lane in parts[:3]:
            unpack_lane(lane)
            if tail and lane != ZERO:
                raise ValueError('tail')
        return cls(parts[:3], parts[3:])
