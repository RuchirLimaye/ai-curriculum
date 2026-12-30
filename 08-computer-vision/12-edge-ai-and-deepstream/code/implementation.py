from .fundamentals import raw_frame_bytes
def stream_bandwidth_mbps(width: int, height: int, fps: float, num_streams: int = 1) -> float:
    return (raw_frame_bytes(width, height) * fps * num_streams) / (1024 * 1024)
