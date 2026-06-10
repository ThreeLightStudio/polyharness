# Token Benchmark Notes

[한국어](token-benchmark-notes.ko.md)

Date: `2026-06-08`

This note explains how to interpret the token measurements used by PolyHarness.

## Baseline

For measuring main-LLM input-token reduction, compare the main model's prompt tokens for an original Korean prompt against an equivalent English prompt.

```text
original Korean prompt_eval_count
vs
equivalent English prompt_eval_count
```

Primary metric:

```text
input_token_reduction = 1 - (english_prompt_eval_count / korean_prompt_eval_count)
```

Total-token numbers are useful context, but they are not the primary claim. In chat tasks, answer length can dominate total tokens and can vary between otherwise equivalent runs.

## Long Prompt Fixtures

- Korean: `docs/benchmarks/long-chat-ko.txt`
- English: `docs/benchmarks/long-chat-en.txt`

These files are intended to carry the same meaning and can be sent directly to Ollama when measuring raw tokenizer behavior without the PolyHarness proxy.

## Long Prompt Direct Ollama Result

Model:

```text
gemma4:26b-a4b-it-q4_K_M
```

Korean long prompt sent directly to Ollama:

```text
prompt_eval_count: 594
eval_count: 2614
total_tokens: 3208
```

Equivalent English long prompt sent directly to Ollama:

```text
prompt_eval_count: 525
eval_count: 2390
total_tokens: 2915
```

Observed reduction:

```text
input token reduction = 1 - (525 / 594) = 11.62%
total token reduction = 1 - (2915 / 3208) = 9.13%
```

The input-token reduction exists, but for this model and fixture it is modest. A safer public claim is main-LLM input-token reduction for Korean-heavy chat contexts, especially when prompts or accumulated conversation history are long.

## Recommended Claim

```text
PolyHarness reduces main-LLM input-token load for Korean-heavy chat contexts by normalizing Korean prompts into English before the main model call.
```

Avoid claiming:

```text
PolyHarness dramatically reduces total LLM token usage for every chat request.
```

Future benchmarks should focus on longer accumulated chat history, repeated multi-turn requests, and Korean-heavy context blocks, because single-turn chat responses can be dominated by output tokens.

## Related Files

- [Benchmark README](benchmarks/README.md)
- [Latest benchmark summary](benchmarks/results/latest/summary.md)
- [Static result page note](static-result-page-note.md)

## Shell Note

Avoid using `PROMPT` as a shell variable in zsh because it can affect the interactive prompt display. Use a neutral variable name instead:

```bash
REQ_CONTENT=$(jq -Rs . < docs/benchmarks/long-chat-ko.txt)
```
