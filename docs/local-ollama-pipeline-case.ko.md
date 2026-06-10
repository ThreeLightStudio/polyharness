# 로컬 Ollama 파이프라인 사례

[English](local-ollama-pipeline-case.md)

기록일: `2026-06-08`

이 문서는 OpenAI API 키 없이 Ollama만으로 PolyHarness 프로토타입을 end-to-end 검증한 기록입니다. 운영 배포 안내가 아니라 초기 실험 결과 보존용 문서입니다.

## 목적

한국어 채팅 요청이 로컬에서 영어로 번역되고, 메인 LLM에는 영어-only 프롬프트로 전달되며, 최종 응답은 다시 한국어로 돌아오는지 확인합니다.

```text
한국어 사용자 입력
  -> 로컬 Ollama 번역 모델이 영어로 변환
  -> 로컬 Ollama 메인 모델이 영어 프롬프트에 답변
  -> 로컬 Ollama 번역 모델이 영어 답변을 한국어로 역번역
  -> 사용자에게 한국어 응답 반환
```

## 실행 설정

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

환경 변수:

- `OLLAMA_MODEL`: 한국어-영어 번역과 영어-한국어 역번역에 사용하는 로컬 서브 모델.
- `OLLAMA_MAIN_MODEL`: 영어 프롬프트를 받아 답변을 생성하는 로컬 메인 모델.
- `OLLAMA_TIMEOUT_SECONDS`: Ollama 번역/메인 호출의 HTTP 타임아웃.
- `POLYHARNESS_DETRANSLATE_MODE`: `auto`이면 원문에 한국어가 있을 때만 역번역.
- `POLYHARNESS_REMOTE_LLM=ollama`: Ollama를 메인 LLM으로 사용.

큰 모델을 사용하면 번역, 메인 추론, 역번역이 순차적으로 호출되어 파이프라인이 느려질 수 있습니다.

## 요청 예시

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

## 디버그 확인

로컬 `/v1/polyharness/debug` 엔드포인트에서 다음을 확인했습니다.

- 원본 요청에 한국어가 포함되어 있음.
- `translated_prompt`에 한국어 문자가 남지 않음.
- `is_clean_english`가 `true`로 기록되어 영어-only 조건을 만족함.
- 번역, 메인 추론, 역번역이 모두 Ollama 로컬 경로로 수행됨.

`/v1/polyharness/debug`를 공개로 노출하지 마세요. 최근 프롬프트와 응답 내용을 메모리에 기록합니다.

## 해석

메인 LLM은 번역된 영어 프롬프트만 봅니다. 원문이 한국어였다는 사실은 영어 메타데이터로 명시하지 않는 한 알 수 없습니다.

메인 모델이 원문 언어를 알아야 하는 워크플로우라면 다음과 같은 영어 메타데이터를 추가할 수 있습니다.

```text
[Original user language: Korean]
```
