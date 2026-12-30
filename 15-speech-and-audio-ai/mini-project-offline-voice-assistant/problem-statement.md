# Problem Statement — Offline Voice Assistant (Streaming VAD + ASR + TTS)

Build an offline, zero-dependency voice-turn pipeline combining energy VAD, ring-buffer chunking, mock streaming CTC ASR, and TTS latency budgeting.

## Why This Matters
Voice interfaces fail in production when silent frames trigger ASR hallucinations or barge-in fails to cancel outbound audio.
