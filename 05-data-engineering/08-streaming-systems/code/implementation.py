from .fundamentals import PartitionLog
class IdempotentConsumer:
    def __init__(self) -> None:
        self.seen_ids: set[str] = set()
        self.committed_offset: int = 0
        self.processed: list[dict] = []

    def consume(self, log: PartitionLog) -> int:
        count = 0
        for rec in log.read_from(self.committed_offset):
            eid = rec["payload"].get("event_id")
            if eid not in self.seen_ids:
                if eid is not None:
                    self.seen_ids.add(eid)
                self.processed.append(rec)
                count += 1
            self.committed_offset = rec["offset"] + 1
        return count
