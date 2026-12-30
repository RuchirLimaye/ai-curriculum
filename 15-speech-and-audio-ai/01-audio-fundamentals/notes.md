# 01 - Audio Fundamentals — Notes

## 1. Problem Statement
Represent continuous acoustic pressure waves as discrete digital PCM samples without aliasing or clipping.

## 2. Prerequisites
[02-mathematics-for-ai/08-numerical-computing](../../02-mathematics-for-ai/08-numerical-computing/notes.md)

## 3. Intuitive Explanation
Sampling discretizes time at $f_s$ Hz; quantization discretizes amplitude into $B$-bit integers. By Nyquist-Shannon, $f_s$ must exceed $2 f_{\max}$ to reconstruct a bandlimited signal without aliasing.

## 4. Formal Definition
- **Nyquist frequency:** $f_{\text{nyq}} = f_s / 2$.
- **PCM SQNR (uniform):** $\approx 6.02 B + 1.76\text{ dB}$.
- **Bitrate:** $f_s \times B \times \text{channels}$.

## 5. Mathematical Derivation
16-bit PCM has $2^{16} = 65{,}536$ levels ($[-32768, 32767]$). Each extra bit doubles amplitude resolution ($20\log_{10}(2) \approx 6.02\text{ dB}$).

## 6. Worked Examples
16 kHz, 16-bit mono speech: $16000 \times 16 \times 1 = 256\text{ kbps}$ ($32\text{ KB/s}$); Nyquist limit $= 8\text{ kHz}$.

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
