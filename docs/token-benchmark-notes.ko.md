# 토큰 벤치마크 노트

[English](token-benchmark-notes.md)

날짜: `2026-06-08`

이 문서는 PolyHarness에서 사용하는 토큰 측정값을 어떻게 해석해야 하는지 설명합니다.

## 기준선

메인 LLM 입력 토큰 절감을 측정할 때는 원본 한국어 프롬프트의 메인 모델 프롬프트 토큰과, 의미가 같은 영어 프롬프트의 프롬프트 토큰을 비교합니다.

```text
원본 한국어 prompt_eval_count
vs
의미가 같은 영어 prompt_eval_count
```

주요 지표:

```text
input_token_reduction = 1 - (english_prompt_eval_count / korean_prompt_eval_count)
```

총 토큰 수는 참고 지표로 유용하지만 핵심 주장은 아닙니다. 채팅 작업에서는 답변 길이가 총 토큰을 크게 좌우하고, 동일한 의미의 요청 사이에서도 답변 길이가 달라질 수 있습니다.

## 긴 프롬프트 픽스처

- 한국어: `docs/benchmarks/long-chat-ko.txt`
- 영어: `docs/benchmarks/long-chat-en.txt`

두 파일은 같은 의미를 담도록 작성되었으며, PolyHarness 프록시 없이 Ollama에 직접 보내 원시 tokenizer 동작을 측정할 때 사용할 수 있습니다.

## 긴 프롬프트 직접 Ollama 결과

모델:

```text
gemma4:26b-a4b-it-q4_K_M
```

한국어 긴 프롬프트를 Ollama에 직접 전송:

```text
prompt_eval_count: 594
eval_count: 2614
total_tokens: 3208
```

의미가 같은 영어 긴 프롬프트를 Ollama에 직접 전송:

```text
prompt_eval_count: 525
eval_count: 2390
total_tokens: 2915
```

관찰된 절감:

```text
input token reduction = 1 - (525 / 594) = 11.62%
total token reduction = 1 - (2915 / 3208) = 9.13%
```

입력 토큰 절감은 있었지만, 이 모델과 픽스처에서는 완만한 수준입니다. 공개용으로는 긴 프롬프트나 누적 대화 이력이 있는 한국어 중심 채팅 문맥에서 메인 LLM 입력 토큰을 줄인다는 표현이 안전합니다.

## 권장 표현

```text
PolyHarness reduces main-LLM input-token load for Korean-heavy chat contexts by normalizing Korean prompts into English before the main model call.
```

피해야 할 표현:

```text
PolyHarness dramatically reduces total LLM token usage for every chat request.
```

향후 벤치마크는 긴 누적 대화 이력, 반복되는 멀티턴 요청, 한국어 중심 컨텍스트 블록에 초점을 맞추는 것이 좋습니다. 단일 턴 채팅은 출력 토큰이 총 토큰을 지배할 수 있기 때문입니다.

## 관련 파일

- [벤치마크 README](benchmarks/README.ko.md)
- [최신 벤치마크 요약](benchmarks/results/latest/summary.ko.md)
- [정적 결과 페이지 노트](static-result-page-note.ko.md)

## 셸 노트

zsh에서 `PROMPT`를 셸 변수로 쓰지 마세요. 인터랙티브 프롬프트 표시가 바뀔 수 있습니다. 대신 중립적인 변수명을 사용하세요.

```bash
REQ_CONTENT=$(jq -Rs . < docs/benchmarks/long-chat-ko.txt)
```
