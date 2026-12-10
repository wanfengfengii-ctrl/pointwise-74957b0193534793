from struct import pack_into
from zlib import crc32


class Channel:
    """Deterministic line conditioner on the commissioning bench."""

    def __init__(self, faults=None):
        self.faults = dict(faults or {})

    def transfer(self, slot, raw):
        mode = self.faults.get(slot)
        if mode is None:
            return raw
        if mode == 'lost':
            return b''
        if mode == 'truncated':
            return raw[:-3]
        data = bytearray(raw)
        if mode == 'checksum':
            data[-1] ^= 1
            return bytes(data)
        if mode == 'magic':
            data[0] ^= 1
        elif mode == 'slot':
            pack_into('<I', data, 4, slot + 1)
        elif mode == 'length':
            pack_into('<H', data, 10, 234)
        elif mode == 'padding':
            data[58] |= 0x80
        else:
            raise ValueError('unknown line condition')
        pack_into('<I', data, len(data) - 4, crc32(data[:-4]))
        return bytes(data)
