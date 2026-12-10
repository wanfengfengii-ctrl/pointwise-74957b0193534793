import unittest
from zlib import crc32
from press.adc_stream import SCAN, strokes
from press.stimulus import trial, sweep
from press.session import Session
from press.station import Station
from press.transmitter import Transmitter
from press.channel import Channel
from press.coupler import Coupler


class Original(unittest.TestCase):
    def test_adc_and_complete_shift(self):
        raw = b''.join(SCAN.pack(i, 100 + i, 4000 - i) for i in range(31))
        sample, = strokes([raw[:7], raw[7:]])
        self.assertEqual(sample.lanes[1], tuple(range(100, 131)))
        s = Session(sizes=(1, 47, 2))
        log = list(s.run([sample]))
        self.assertEqual([c.status for c in log], ['ok'] * 5)
        self.assertEqual(s.original(0).at, 0)
        self.assertEqual(s.original(0).original, sample)
        self.assertEqual(s.original(0).span, 4000)
        self.assertEqual(s.shift.meter.sent_octets, 1255)

    def test_frozen_good_packet(self):
        lane = (1 << 360).to_bytes(47, 'little')
        raw = bytes.fromhex('504c3132000000000001eb00') + lane * 3 + bytes(94)
        raw += crc32(raw).to_bytes(4, 'little')
        c = Coupler((7, 1)).drain(Station(), raw)
        entry, = c.deliveries
        self.assertEqual((c.slot, c.status, entry.span), (0, 'ok', 1))
        self.assertEqual(entry.original.lanes, ((0,) * 30 + (1,),) * 3)

    def test_reject_slot(self):
        reading, = trial([(300, 600, 1200)])
        packet = Transmitter().send(reading)
        for mode in ('lost', 'magic', 'slot', 'length', 'padding', 'checksum', 'truncated'):
            with self.subTest(mode=mode):
                arrived = Channel({0: mode}).transfer(0, packet)
                c = Coupler((1,)).drain(Station(), arrived)
                self.assertEqual((c.status, c.deliveries), (mode, ()))

    def test_single_gap_and_empty(self):
        data = list(sweep(5, 41))
        s = Session({3: 'lost'})
        list(s.run(data))
        self.assertEqual([s.original(i).original for i in range(5)], data)
        empty = Session()
        log = list(empty.run([]))
        self.assertEqual(len(log), 4)
        self.assertFalse(any(c.deliveries for c in log))


if __name__ == '__main__':
    unittest.main()
