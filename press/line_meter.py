from dataclasses import dataclass


@dataclass(frozen=True)
class Transfer:
    slot: int
    sent: int
    arrived: int


class LineMeter:
    def __init__(self):
        self.transfers = []
        self.sent_octets = 0
        self.arrived_octets = 0

    def observe(self, slot, emitted, arrived):
        if slot != len(self.transfers):
            raise ValueError('meter contact out of sequence')
        row = Transfer(slot, len(emitted), len(arrived))
        self.transfers.append(row)
        self.sent_octets += row.sent
        self.arrived_octets += row.arrived
