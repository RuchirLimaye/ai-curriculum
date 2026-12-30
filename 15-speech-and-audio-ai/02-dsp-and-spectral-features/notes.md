# 02 - DSP & Spectral Features — Notes

## 1. Problem Statement
Transform time-domain waveforms into time-frequency representations (STFT, Mel spectrograms, MFCCs) suited for speech models.

## 2. Prerequisites
[01-audio-fundamentals](../01-audio-fundamentals/README.md)

## 3. Intuitive Explanation
The DFT decomposes a window of $N$ samples into frequency bins; STFT slides overlapping Hann-windowed frames across time. The Mel scale warps Hz to match human logarithmic pitch perception.

## 4. Formal Definition
- **DFT:** $X[k] = \sum_{n=0}^{N-1} x[n] e^{-j 2\pi k n / N}$.
- **Mel scale:** $m = 2595 \log_{10}(1 + f / 700)$.
- **Pre-emphasis:** $y[n] = x[n] - \alpha x[n-1]$ ($\alpha \approx 0.97$).

## 5. Mathematical Derivation
A 25 ms frame at 16 kHz has $N = 400$ samples; a 10 ms hop is $160$ samples (100 frames/sec).

## 6. Worked Examples
700 Hz maps to $2595 \log_{10}(2) \approx 781.2\text{ mel}$.

## 7. Implementation
See `code/fundamentals.py`, `code/implementation.py`, `code/experiments.py`, and `tests/test_module.py`.

## 8. Engineering Applications
Used in production speech transcription, voice assistants, meeting diarization, and real-time audio pipelines.

## 9. Limitations & Failure Modes
Background noise, room reverberation, overlapping speakers, and endpointing cutoffs.

## 10. Assessment Questions
See [worksheet.md](worksheet.md).

## 11. Advanced Reading
Jurafsky & Martin, *Speech and Language Processing* (Ch. 16); Radford et al. (2022), *Whisper*.
