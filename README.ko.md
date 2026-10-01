# PolyHarness


> **상태:** 유지보수는 종료되었습니다. 연구 참고 자료로 보존하며 GitHub 저장소는 archive 처리하지 않았습니다.

[English](README.md)

**배포된 실험 페이지 보기:** https://threelightstudio.github.io/polyharness/

PolyHarness는 한국어 중심 채팅 입력을 메인 LLM 호출 전에 영어로 번역/압축하면, 한국어 사용자 경험을 유지하면서 메인 LLM 프롬프트 토큰 사용량을 줄일 수 있는지 검증하기 위한 실험용 FastAPI 프록시입니다.

이 저장소는 연구 프로토타입이며 운영용 프록시가 아닙니다. 스트리밍, 인증, 레이트 리밋, 재시도 정책, 관측성, 배포 하드닝, 공개 디버그 접근 제어는 의도적으로 범위 밖입니다.

## 동작 흐름

```text
한국어 사용자 프롬프트
  -> 로컬 한국어-영어 번역/압축
  -> 메인 LLM으로 영어-only 페이로드 전달
  -> 영어 메인 LLM 응답
  -> 선택적 영어-한국어 역번역
  -> 한국어 사용자 응답
```

프록시는 OpenAI 호환 `/v1/chat/completions` 엔드포인트를 제공합니다. mock 모드에서는 API 키, Ollama, 원격 LLM 없이도 테스트할 수 있습니다.

## 현재 결과

최신 Ollama 벤치마크 생성 시각은 `2026-06-08T23:20:29`입니다.

- Raw calls: `120`
- 한국어/영어 페어 비교: `60`
- 평균 프롬프트 토큰 절감률: `11.4%`
- 중앙값 프롬프트 토큰 절감률: `11.27%`
- 평균 총 토큰 절감률: `7.33%`

이 수치는 테스트한 모델, 프롬프트, 반복 수준, 측정 환경에 한정됩니다. 생성 답변 길이가 달라질 수 있으므로 총 토큰 절감은 프롬프트 토큰 절감보다 불안정합니다. 2026년 6월 8일 실행은 Ollama의 `gemma4:26b-a4b-it-q4_K_M`, 합성 프롬프트 20쌍, 반복 횟수 1·3·6을 사용했습니다(원시 호출 120회 / 페어 비교 60회). 벤치마크는 Ollama를 직접 호출하며 FastAPI 프록시 경로를 측정하지 않습니다. [벤치마크 설정과 결과](docs/benchmarks/README.ko.md)를 참고하세요.

## 저장소 구조

```text
polyharness/
├── proxy/
│   ├── main.py              # FastAPI 프록시 서버
│   ├── translator.py        # Mock 및 Ollama 번역 레이어
│   └── requirements.txt
├── benchmarks/
│   └── ollama_token_benchmark.py
├── docs/
│   ├── index.html           # GitHub Pages 정적 실험 리포트
│   ├── README.md            # 문서 인덱스
│   ├── *.ko.md              # 한국어 문서
│   └── benchmarks/
├── test_proxy.py            # 로컬 스모크 테스트
└── README.md
```

## 빠른 시작

필요한 것:

- Python 3.8+
- `pip`
- 선택: 로컬 모델 테스트용 Ollama

가상환경을 만들고 의존성을 설치합니다.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r proxy/requirements.txt
```

mock 모드로 프록시를 시작합니다.

```bash
POLYHARNESS_TRANSLATION_MODE=mock \
POLYHARNESS_REMOTE_LLM=mock \
.venv/bin/python -m uvicorn proxy.main:app --host 127.0.0.1 --port 8000
```

다른 터미널에서 스모크 테스트를 실행합니다.

```bash
.venv/bin/python test_proxy.py
```

이 테스트는 서버 연결, 한국어 원문 기록, 번역 프롬프트의 한국어 제거, 영어-only 페이로드 표시, 역번역 경로를 확인합니다.

최신 로컬 디버그 로그를 확인합니다.

```bash
curl -s http://127.0.0.1:8000/v1/polyharness/debug
```

이 디버그 엔드포인트를 공개 네트워크에 노출하지 마세요. 최근 프롬프트와 응답 내용을 메모리에 저장합니다.

## Ollama 모드

Ollama 모드는 번역과 메인 추론을 모두 로컬에서 실행합니다. 아래 모델명은 테스트 환경 기준이며 환경 변수로 바꿀 수 있습니다.

```bash
ollama pull qwen2.5:1.5b-instruct
ollama pull gemma4:26b-a4b-it-q4_K_M
```

프록시를 시작합니다.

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

요청을 보냅니다.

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

이후 디버그 로그를 확인합니다.

```bash
curl -s http://127.0.0.1:8000/v1/polyharness/debug
```

`OLLAMA_MODEL`은 번역과 역번역에 사용됩니다. `OLLAMA_MAIN_MODEL`은 메인 답변 생성에 사용됩니다. 큰 모델을 양쪽에 모두 쓰면 Ollama 호출이 여러 번 발생해 요청이 느려질 수 있습니다.

## 원격 모드

`OPENAI_API_KEY`가 있으면 OpenAI Chat Completions 엔드포인트로 요청을 보내는 원격 모드도 포함되어 있습니다.

```bash
POLYHARNESS_TRANSLATION_MODE=mock \
POLYHARNESS_REMOTE_LLM=real \
OPENAI_API_KEY='...' \
.venv/bin/python -m uvicorn proxy.main:app --host 127.0.0.1 --port 8000
```

API 키나 `.env` 파일을 커밋하지 마세요.

## 벤치마크

벤치마크 자료는 [docs/benchmarks](docs/benchmarks/README.md)에 있습니다. 벤치마크 스크립트는 Ollama를 직접 호출하며 FastAPI 프록시 경로를 테스트하지 않습니다.

기본 벤치마크 실행:

```bash
.venv/bin/python benchmarks/ollama_token_benchmark.py \
  --model gemma4:26b-a4b-it-q4_K_M \
  --repeats 1 3 6 \
  --out-dir docs/benchmarks/results/latest
```

주요 지표는 프롬프트 토큰 절감률입니다.

```text
1 - (english_prompt_eval_count / korean_prompt_eval_count)
```

## 정적 결과 뷰어

브라우저에서 `docs/index.html`을 열면 정적 실험/결과 페이지를 볼 수 있습니다. GitHub Pages가 `/docs` source에서 바로 배포할 수 있는 파일입니다. 호스팅 제품 랜딩 페이지가 아니라 연구 산출물입니다.

## GitHub Pages

현재 저장소에서 GitHub Pages를 설정합니다.

1. GitHub에서 저장소를 엽니다.
2. `Settings` -> `Pages`로 이동합니다.
3. `Build and deployment`에서 `Source`를 `Deploy from a branch`로 설정합니다.
4. branch는 `main`, folder는 `/docs`를 선택합니다.
5. 저장한 뒤 GitHub가 사이트를 게시할 때까지 기다립니다.

사이트는 다음 주소로 열립니다.

```text
https://<owner>.github.io/<repo>/
```

커스텀 도메인을 쓸 경우 같은 Pages 설정 화면에서 도메인을 추가합니다. 도메인을 정한 뒤에는 해당 도메인만 적은 `docs/CNAME` 파일을 추가하면 됩니다.

## 문서

[docs/README.ko.md](docs/README.ko.md)에서 시작하세요. 영어 문서는 기본 파일명이며 한국어 문서는 `.ko.md` 접미사를 사용합니다.

## 라이선스

MIT
