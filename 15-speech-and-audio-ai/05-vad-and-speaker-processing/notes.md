# 05 - Voice Activity Detection & Speaker Processing — Notes

## 1. Problem Statement
Segment speech from silence/noise (VAD), verify speaker identity, and diarize multi-speaker audio.

## 2. Prerequisites
[02-dsp-and-spectral-features](../02-dsp-and-spectral-features/README.md)

## 3. Intuitive Explanation
VAD filters silent frames before ASR (cutting hallucinations and cost). Speaker verification compares L2-normalized x-vector/ECAPA-TDNN embeddings via cosine similarity; diarization clusters those embeddings over time.

## 4. Formal Definition
- **Frame RMS Energy:** $\sqrt{\frac{1}{N}\sum_{n=0}^{N-1} x[n]^2}$.
- **Verification:** Accept iff $\cos(e_{\text{enroll}}, e_{\text{test}}) \ge \tau$.

## 5. Mathematical Derivation
Silence frame `[0.001, -0.001]` has RMS `0.001 < 0.02` -> non-speech; speech `[0.2, -0.2]` has RMS `0.2 >= 0.02` -> active.

## 6. Worked Examples
Cosine similarity threshold $\tau$ trades False Acceptance Rate (FAR) vs False Rejection Rate (FRR).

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
