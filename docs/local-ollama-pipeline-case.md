# Local Ollama Pipeline Case

[한국어](local-ollama-pipeline-case.ko.md)

Recorded: `2026-06-08`

This document records an end-to-end PolyHarness prototype test that used only Ollama. No OpenAI API key was required. The purpose is to preserve an early experiment, not to describe a production deployment.

## Goal

Confirm that a Korean chat request can be translated locally, sent to the main LLM as an English-only prompt, and then returned to the user in Korean.

```text
Korean user input
  -> local Ollama translation model converts it to English
  -> local Ollama main model answers the English prompt
  -> local Ollama translation model detranslates the English answer to Korean
  -> Korean response is returned to the user
```

## Setup

```bash
POLYHARNESS_TRANSLATION_MODE=ollama \
POLYHARNESS_REMOTE_LLM=ollama \
OLLAMA_API_URL=http://localhost:11434 \
OLLAMA_MODEL='qwen2.5:1.5b-instruct' \
OLLAMA_MAIN_MODEL='gemma4:26b-a4b-it-q4_K_M' \
OLLAMA_TIMEOUT_SECONDS=300 \
POLYHARNESS_DETRANSLATE_MODE=auto \
.venv/bin/python -m uvicorn proxy.main:app --host 127.0.0.1 --port 8000
```

Environment variables:

- `OLLAMA_MODEL`: local sub-model used for Korean-to-English translation and English-to-Korean detranslation.
- `OLLAMA_MAIN_MODEL`: local main model that receives the English prompt and generates the answer.
- `OLLAMA_TIMEOUT_SECONDS`: HTTP timeout for Ollama translation and main-model calls.
- `POLYHARNESS_DETRANSLATE_MODE`: `auto` detranslates only when the original prompt contains Korean.
- `POLYHARNESS_REMOTE_LLM=ollama`: uses Ollama as the main LLM.

Large models can make the pipeline slow because translation, main inference, and detranslation are sequential calls.

## Request

```bash
curl -s http://127.0.0.1:8000/v1/chat/completions \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "local-ollama",
    "messages": [
      {
        "role": "user",
        "content": "이번 주말에 친구 두 명과 서울에서 비 오는 날에도 할 수 있는 하루 일정을 짜줘. 예산은 1인당 5만원이고, 너무 붐비는 곳은 피하고 싶어. 점심 메뉴, 이동 동선, 대화가 어색하지 않게 할 활동까지 포함해서 추천해줘."
      }
    ],
    "temperature": 0.7
  }'
```

## Debug Check

The local `/v1/polyharness/debug` endpoint confirmed:

- The original request contained Korean.
- `translated_prompt` did not contain Korean characters.
- `is_clean_english` was `true`, so the outgoing payload satisfied the English-only check.
- Translation, main inference, and detranslation all ran locally through Ollama.

Do not expose `/v1/polyharness/debug` publicly. It records recent prompt and response content in memory.

## Interpretation

The main LLM only sees the translated English prompt. It does not know that the original user input was Korean unless that fact is explicitly added as English metadata.

For workflows that need the main model to know the original language, add English metadata such as:

```text
[Original user language: Korean]
```
