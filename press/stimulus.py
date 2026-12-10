from random import Random
from .adc_stream import SCAN, strokes


def trial(levels):
    for triple in levels:
        yield from strokes([SCAN.pack(*triple) * 31])


def sweep(count, seed):
    rng = Random(seed)
    def scans():
        for _ in range(count * 31):
            yield SCAN.pack(*(rng.randrange(4096) for _ in range(3)))
    yield from strokes(scans())
