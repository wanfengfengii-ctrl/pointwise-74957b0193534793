from struct import Struct

LAYOUT = Struct('<4sIBBH')
BODY = 235
WIDTH = LAYOUT.size + BODY + 4


def header(slot, tail):
    return LAYOUT.pack(b'PL12', slot, int(tail), 1, BODY)


def inspect(raw, slot, tail):
    magic, number, kind, revision, length = LAYOUT.unpack_from(raw)
    if magic != b'PL12':
        raise ValueError('magic')
    if number != slot:
        raise ValueError('slot')
    if kind != int(tail) or revision != 1:
        raise ValueError('format')
    if length != BODY:
        raise ValueError('length')
