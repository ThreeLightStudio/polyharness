# Ollama Token Benchmark Summary

[한국어](summary.ko.md)

Generated: `2026-06-08T23:20:29`

- Raw calls: `120`
- Paired comparisons: `60`
- Average prompt-token reduction: `11.4%`
- Median prompt-token reduction: `11.27%`
- Average total-token reduction: `7.33%`

## Best Prompt Reduction

- Case: `new_manager_onboarding`
- Repeat: `6`
- Reduction: `25.48%`
- Korean prompt tokens: `1083`
- English prompt tokens: `807`

## Worst Prompt Reduction

- Case: `book_club_launch`
- Repeat: `1`
- Reduction: `1.71%`
- Korean prompt tokens: `175`
- English prompt tokens: `172`

## Notes

This summary is a compact public snapshot. Use `paired-results.csv` for the full per-case table and `raw-results.jsonl` for every Ollama call.

The primary metric is prompt-token reduction:

```text
1 - (english_prompt_eval_count / korean_prompt_eval_count)
```

Total-token reduction is included for context, but generated output length can vary and should not be treated as guaranteed savings.
