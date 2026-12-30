from collections import deque
class AudioRingBuffer:
    def __init__(self, max_chunks: int) -> None:
        if max_chunks <= 0:
            raise ValueError("max_chunks must be positive")
        self._buf: deque[list[float]] = deque(maxlen=max_chunks)
        self.dropped = 0

    def push(self, chunk: list[float]) -> None:
        if len(self._buf) == self._buf.maxlen:
            self.dropped += 1
        self._buf.append(chunk)

    def pop_all(self) -> list[list[float]]:
        items = list(self._buf)
        self._buf.clear()
        return items
