from struct import Struct
from .acquisition import ScanLatch

SCAN = Struct('<3H')


def strokes(chunks):
    pending = bytearray()
    latch = ScanLatch()
    for chunk in chunks:
        pending.extend(chunk)
        end = len(pending) - len(pending) % SCAN.size
        for offset in range(0, end, SCAN.size):
            latch.scan(SCAN.unpack_from(pending, offset))
            if len(latch.scans) == 31:
                yield latch.latch()
        del pending[:end]
    if pending or latch.scans:
        raise ValueError('incomplete ADC stroke')
