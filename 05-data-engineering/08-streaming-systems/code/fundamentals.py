class PartitionLog:
    def __init__(self) -> None:
        self.records: list[dict] = []

    def append(self, key: str, payload: dict) -> int:
        offset = len(self.records)
        self.records.append({"offset": offset, "key": key, "payload": payload})
        return offset

    def read_from(self, offset: int) -> list[dict]:
        if offset < 0:
            raise ValueError("offset must be >= 0")
        return self.records[offset:]
