# Static Result Page Note

[한국어](static-result-page-note.ko.md)

Recorded: `2026-06-09`

Public cleanup note: `2026-06-10`

`docs/index.html` is the GitHub Pages static experiment/result artifact. It should be presented as a historical research page, not as an active product landing page.

## Public Positioning

- Status: experimental research prototype.
- Test status: completed local benchmark run.
- Maintenance: not actively maintained unless stated otherwise.
- Intended use: research reference and local reproduction.
- Not intended for: production proxy use, active hosted-service claims, or promotional positioning.

## Safe Benchmark Copy

```text
In a 2026-06-08 Ollama benchmark run, translating Korean prompts into English before the main LLM call reduced prompt tokens by about 11.4% on average across 60 Korean/English prompt-pair comparisons.
```

Use the limitation next to the metric:

```text
This result reflects the tested model, prompts, repeat levels, and measurement setup. Total-token savings were smaller and less stable because generated output length varied.
```

## Avoid These Claims

- All requests will have lower total token usage.
- Korean prompts always produce large cost savings after being translated into English.
- PolyHarness is production-ready.
- The benchmark predicts savings for other models or datasets.

## Keep In The Page

- The tested pipeline: Korean input -> local translation/compression -> English prompt -> main LLM -> optional Korean detranslation.
- The measured benchmark result and benchmark date.
- The distinction between prompt-token reduction and total-token reduction.
- Known limitations and non-goals.

If the repository grows, prefer replacing `docs/index.html` with a shorter docs page or example report rather than turning it into marketing copy.
