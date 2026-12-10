from press.session import Session
from press.stimulus import trial
from press_demo import LEVELS


def main():
    data = list(trial(LEVELS))
    s = Session({0: 'checksum', 1: 'truncated'}, sizes=(1, 12, 46))
    log = list(s.run(data))
    if [c.status for c in log] != ['checksum', 'truncated'] + ['ok'] * 5:
        raise RuntimeError('incident input did not reach the intended slots')
    errors = []
    for tick, reading in enumerate(data):
        e = s.original(tick)
        deadline = tick + 4 if tick < 2 else tick
        events = [item for c in log for item in c.deliveries if item.tick == tick]
        at = None if e is None else e.at
        span = None if e is None else e.span
        print(f'tick={tick} at={at} span={span} copies={len(events)}')
        if e is None or e.original != reading or len(events) != 1 or not tick <= at <= deadline:
            errors.append(tick)
    if errors:
        print('PRESS_REVIEW_GAP', *errors)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
