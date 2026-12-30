from .fundamentals import PartitionLog
from .implementation import IdempotentConsumer
if __name__ == "__main__":
    log = PartitionLog(); log.append("k1", {"event_id": "e1"}); log.append("k1", {"event_id": "e1"})
    c = IdempotentConsumer(); print({"processed": c.consume(log), "offset": c.committed_offset})
