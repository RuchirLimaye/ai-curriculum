# 06 - Real-Time Audio Systems & Voice Agents — Notes

## 1. Problem Statement
Orchestrate streaming VAD -> ASR -> LLM -> TTS under strict turn-taking latency budgets (<500 ms) with barge-in cancellation.

## 2. Prerequisites
[03-automatic-speech-recognition](../03-automatic-speech-recognition/README.md), [04-text-to-speech](../04-text-to-speech/README.md), [05-vad-and-speaker-processing](../05-vad-and-speaker-processing/README.md)

## 3. Intuitive Explanation
Natural conversation requires end-to-end voice-to-voice latency under ~500 ms. Stream audio in 20–30 ms chunks through a ring buffer, stream LLM tokens by sentence into TTS, and cancel TTS immediately when VAD detects user barge-in.

## 4. Formal Definition
- **E2E Voice Latency:** $T_{\text{VAD\_endpoint}} + T_{\text{ASR\_final}} + T_{\text{LLM\_TTFT}} + T_{\text{TTS\_first\_chunk}}$.

## 5. Mathematical Derivation
If endpointing=200ms, ASR=80ms, LLM TTFT=180ms, TTS first audio=90ms -> total = 550ms.

## 6. Worked Examples
Barge-in event clears the outbound TTS audio queue and cancels the active LLM/TTS generation task.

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
