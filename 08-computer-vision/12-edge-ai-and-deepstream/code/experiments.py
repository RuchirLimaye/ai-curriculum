from .fundamentals import raw_frame_bytes
from .implementation import stream_bandwidth_mbps
if __name__ == "__main__":
    print({"frame_bytes": raw_frame_bytes(1920, 1080), "bw_4_streams_mbps": round(stream_bandwidth_mbps(1920, 1080, 30.0, 4), 2)})
