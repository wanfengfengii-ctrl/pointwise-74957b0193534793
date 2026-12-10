class Panel:
    def __init__(self):
        self.last_slot = -1
        self.current = None
        self.recovered = []

    def contact(self, close):
        if close.slot != self.last_slot + 1:
            raise ValueError('missing close notification')
        self.last_slot = close.slot
        self.current = None
        for entry in close.deliveries:
            if entry.tick == close.slot:
                self.current = entry
            else:
                self.recovered.append(entry)

    def current_span(self):
        return None if self.current is None else self.current.span
