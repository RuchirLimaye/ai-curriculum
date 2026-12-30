from .fundamentals import real_time_factor
from .implementation import estimate_mel_frames
if __name__ == "__main__":
    print({"rtf": real_time_factor(0.2, 4.0), "mel_frames_4s": estimate_mel_frames(4.0)})
