# 04 - Text-to-Speech (TTS) — Notes

## 1. Problem Statement
Synthesize natural, intelligible speech waveforms from text with low latency.

## 2. Prerequisites
[02-dsp-and-spectral-features](../02-dsp-and-spectral-features/README.md)

## 3. Intuitive Explanation
Modern neural TTS splits into text-to-acoustic (phonemes -> Mel spectrogram via FastSpeech2/VITS/flow-matching) and a neural vocoder (Mel -> waveform via HiFi-GAN). Evaluation combines intelligibility (round-trip ASR WER) and naturalness (MOS / UTMOS).

## 4. Formal Definition
- **Real-Time Factor (RTF):** $\text{compute\_time} / \text{audio\_duration}$ (must be $< 1.0$, ideally $< 0.1$ for streaming).

## 5. Mathematical Derivation
Synthesizing 4.0s of audio in 0.2s gives $\text{RTF} = 0.05$ ($20\times$ faster than real time).

## 6. Worked Examples
RTF = 0.05; round-trip WER = 3.2%.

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
