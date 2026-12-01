# Day 62 — distinguish refusals from wrong report selection

1 December 2026

I added per-question confidence and refusal reasons to the existing
challenge output. I reran the same 12 questions on the local model
using an exported, verified artifact. Three valid requests hit the
domain check, two were below threshold and one was labelled
unsupported. One comparison was still accepted as a summary, which
is a different failure from refusal. The model and threshold are
unchanged. This suggests testing domain wording separately from
confidence; a threshold change alone would not address either the
domain check or the unsupported label. No reports were run by this
challenge, and the confidence values are not calibrated probabilities.

Operations verification passed: 269 tests and the existing routing,
grounding, question, proposal and replay checks. The local classifier
ran; no generative model ran.
