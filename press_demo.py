from press.session import Session
from press.stimulus import trial

LEVELS = [(100, 400, 900), (200, 500, 1100), (300, 600, 1200)]


def show():
    s = Session({0: 'checksum', 1: 'truncated'}, sizes=(2, 17, 1))
    for c in s.run(trial(LEVELS + [(300, 600, 1200)] * 4)):
        sent = s.shift.meter.transfers[c.slot].sent
        print(f'slot={c.slot} sent={sent} received={c.received} status={c.status}')
        for e in sorted(c.deliveries, key=lambda entry: entry.tick):
            print(f'at={e.at} tick={e.tick} span={e.span}')
    for tick in range(3):
        entry = s.original(tick)
        value = 'missing' if entry is None else (entry.at, entry.span)
        print(f'review[{tick}]={value}')


if __name__ == '__main__':
    show()
