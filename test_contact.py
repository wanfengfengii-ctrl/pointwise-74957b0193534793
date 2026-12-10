import unittest
from press.session import Session
from press.stimulus import sweep


class ContactReview(unittest.TestCase):
    def check_shift(self, data, faults, sizes):
        s = Session(faults, sizes)
        seen = set()
        for c in s.run(iter(data)):
            self.assertEqual(s.shift.meter.transfers[c.slot].sent, 251)
            self.assertEqual(c.status, faults.get(c.slot, 'ok'))
            for e in c.deliveries:
                self.assertNotIn(e.tick, seen)
                self.assertTrue(0 <= e.tick < len(data))
                self.assertTrue(e.tick <= c.slot <= e.tick + 4)
                self.assertEqual(e.at, c.slot)
                self.assertEqual(e.original.lanes, data[e.tick].lanes)
                flat = sum(data[e.tick].lanes, ())
                self.assertEqual(e.span, max(flat) - min(flat))
                self.assertEqual(s.original(e.tick), e)
                seen.add(e.tick)
            if c.slot < len(data) and c.status == 'ok':
                self.assertIn(c.slot, seen)
            if 0 <= c.slot - 4 < len(data):
                self.assertIn(c.slot - 4, seen)
        self.assertEqual(seen, set(range(len(data))))
        self.assertEqual(len(s.shift.meter.transfers), len(data) + 4)

    def test_pairs(self):
        data = list(sweep(8, 41))
        for a in range(12):
            for b in range(a + 1, 12):
                with self.subTest(a=a, b=b):
                    self.check_shift(data, {a: 'checksum', b: 'lost'}, (7, 1, 24))

    def test_full_shift(self):
        data = list(sweep(256, 41))
        modes = ('magic', 'slot', 'length', 'padding', 'checksum', 'truncated', 'lost')
        indices = [i for i in range(260) if i % 5 in (0, 4)]
        faults = {s: modes[n % len(modes)] for n, s in enumerate(indices)}
        for sizes in ((251,), (1,)):
            self.check_shift(data, faults, sizes)

    def test_last_stroke(self):
        self.check_shift(list(sweep(1, 42)), {0: 'truncated', 2: 'lost'}, (13,))


if __name__ == '__main__':
    unittest.main()
