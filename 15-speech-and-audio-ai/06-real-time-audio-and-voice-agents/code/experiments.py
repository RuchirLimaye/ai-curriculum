from .fundamentals import AudioRingBuffer
from .implementation import voice_turn_latency_ms
if __name__ == "__main__":
    rb = AudioRingBuffer(2); rb.push([0.1]); rb.push([0.2]); rb.push([0.3])
    print({"dropped": rb.dropped, "e2e_ms": voice_turn_latency_ms(200, 80, 180, 90)})
