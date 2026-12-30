# 03 - Automatic Speech Recognition (ASR) — Notes

## 1. Problem Statement
Transcribe variable-length audio into text using CTC alignment or encoder-decoder architectures like Whisper.

## 2. Prerequisites
[02-dsp-and-spectral-features](../02-dsp-and-spectral-features/README.md), [04-deep-learning/07-transformers](../../04-deep-learning/07-transformers/README.md)

## 3. Intuitive Explanation
Acoustic frames outnumber text characters ($T \gg U$). CTC introduces a blank token `$\epsilon$` and collapses repeats (`a a _ a -> aa`). Whisper uses a log-Mel encoder + autoregressive Transformer decoder trained on 680k+ hours.

## 4. Formal Definition
- **CTC collapse:** Remove consecutive duplicates, then strip blank tokens $\epsilon$.
- **WER:** $(S + D + I) / N_{\text{ref}}$.

## 5. Mathematical Derivation
For `["c", "c", "<blk>", "a", "t", "t"]`, collapsing duplicates gives `["c", "<blk>", "a", "t"]`, stripping `<blk>` gives `"cat"`.

## 6. Worked Examples
Ref `"the cat sat"`, Hyp `"a cat"` -> 1 sub + 1 del = $2/3 = 66.7\%$ WER.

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
