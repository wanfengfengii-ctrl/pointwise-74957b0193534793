from .header import WIDTH
from .frame import Frame


class Inlet:
    def __init__(self):
        self.data = bytearray()
        self.received = 0

    def feed(self, chunk):
        self.received += len(chunk)
        room = WIDTH - len(self.data)
        self.data.extend(memoryview(chunk)[:room])

    def finish(self, slot, tail):
        count = self.received
        data = self.data
        self.__init__()
        if not count:
            return 'lost', None
        if count < WIDTH:
            return 'truncated', None
        if count > WIDTH:
            return 'length', None
        try:
            frame = Frame.read(bytes(data), slot, tail)
        except ValueError as exc:
            return str(exc), None
        return 'ok', frame
