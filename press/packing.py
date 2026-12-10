SIZE = 47
ZERO = bytes(SIZE)


def pack_lane(values):
    word = sum(x << (12 * i) for i, x in enumerate(values))
    return word.to_bytes(SIZE, 'little')


def unpack_lane(data):
    if len(data) != SIZE or data[-1] & 0xf0:
        raise ValueError('padding')
    word = int.from_bytes(data, 'little')
    return tuple((word >> (12 * i)) & 4095 for i in range(31))
