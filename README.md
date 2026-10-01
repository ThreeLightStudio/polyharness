# PolyHarness


> **Status:** Maintenance has ended. This repository is retained as a research reference; the GitHub repository is not archived.

[한국어](README.ko.md)

**View the published experiment page:** https://threelightstudio.github.io/polyharness/

PolyHarness is an experimental FastAPI proxy for testing whether Korean-heavy chat input can be translated into English before the main LLM call, reducing main-LLM prompt-token usage while preserving a Korean-facing chat experience.

It is a research prototype, not a production proxy. Streaming, authentication, rate limiting, retry policy, observability, deployment hardening, and public debug access control are intentionally out of scope.

## What It Does

```text
Korean user prompt
  -> local Korean-to-English translation/compression
  -> English-only payload to the main LLM
  -> English main-LLM response
  -> optional English-to-Korean detranslation
  -> Korean-facing response
```

The proxy exposes an OpenAI-compatible `/v1/chat/completions` endpoint. In mock mode it can be tested without API keys, Ollama, or a remote LLM.

## Recorded benchmark result (June 8, 2026)

The latest recorded Ollama benchmark was generated on `2026-06-08T23:20:29`.

- Raw calls: `120`
- Paired Korean/English comparisons: `60`
- Average prompt-token reduction: `11.4%`
- Median prompt-token reduction: `11.27%`
- Average total-token reduction: `7.33%`

These numbers are specific to the tested model, prompts, repeat levels, and measurement setup. Total-token savings are less stable than prompt-token savings because generated answer length can vary. The June 8 run used Ollama with `gemma4:26b-a4b-it-q4_K_M`, 20 synthetic prompt pairs, and repeat levels 1, 3, and 6 (120 raw calls / 60 paired comparisons). The benchmark calls Ollama directly; it does not measure the FastAPI proxy path. See [benchmark setup and artifacts](docs/benchmarks/README.md).

## Repository Layout

```text
polyharness/
├── proxy/
│   ├── main.py              # FastAPI proxy server
│   ├── translator.py        # Mock and Ollama translation layer
│   └── requirements.txt
├── benchmarks/
│   └── ollama_token_benchmark.py
├── docs/
│   ├── index.html           # GitHub Pages static experiment report
│   ├── README.md            # Documentation index
│   ├── *.ko.md              # Korean versions
│   └── benchmarks/
├── test_proxy.py            # Local smoke test
└── README.md
```

## Quick Start

Requirements:

- Python 3.8+
- `pip`
- Optional: Ollama, for local model tests

Create a virtual environment and install dependencies:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r proxy/requirements.txt
```

Start the proxy in mock mode:

```bash
POLYHARNESS_TRANSLATION_MODE=mock \
POLYHARNESS_REMOTE_LLM=mock \
.venv/bin/python -m uvicorn proxy.main:app --host 127.0.0.1 --port 8000
```

In another terminal, run the smoke test:

```bash
.venv/bin/python test_proxy.py
```

The test checks that the server is reachable, Korean input is recorded, the translated prompt contains no Korean characters, the outgoing payload is marked as clean English, and the response returns through the detranslation path.

Inspect the latest local debug logs:

```bash
curl -s http://127.0.0.1:8000/v1/polyharness/debug
```

Do not expose this debug endpoint on a public network. It stores recent prompt and response content in memory.

## Ollama Mode

Ollama mode keeps both translation and main inference local. Model names below reflect the tested setup and can be changed with environment variables.

```bash
ollama pull qwen2.5:1.5b-instruct
ollama pull gemma4:26b-a4b-it-q4_K_M
```

Start the proxy:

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

Send a request:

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

Then inspect:

```bash
curl -s http://127.0.0.1:8000/v1/polyharness/debug
```

`OLLAMA_MODEL` is used for translation and detranslation. `OLLAMA_MAIN_MODEL` is used for the main answer. Using a large model for both can make each request slow because the pipeline may call Ollama multiple times.

## Remote Mode

The code includes a remote mode that sends requests to OpenAI's Chat Completions endpoint when `OPENAI_API_KEY` is available:

```bash
POLYHARNESS_TRANSLATION_MODE=mock \
POLYHARNESS_REMOTE_LLM=real \
OPENAI_API_KEY='...' \
.venv/bin/python -m uvicorn proxy.main:app --host 127.0.0.1 --port 8000
```

Do not commit API keys or `.env` files.

## Benchmarks

Benchmark artifacts live under [docs/benchmarks](docs/benchmarks/README.md). The benchmark script calls Ollama directly and does not test the FastAPI proxy path.

Run the default benchmark:

```bash
.venv/bin/python benchmarks/ollama_token_benchmark.py \
  --model gemma4:26b-a4b-it-q4_K_M \
  --repeats 1 3 6 \
  --out-dir docs/benchmarks/results/latest
```

The primary metric is prompt-token reduction:

```text
1 - (english_prompt_eval_count / korean_prompt_eval_count)
```

## Static Result Viewer

Open `docs/index.html` in a browser to view the static experiment/result page. GitHub Pages can publish it directly from the `/docs` source. It is a research artifact, not a hosted product landing page.

## GitHub Pages

Use GitHub Pages with the current repository:

1. Open the repository on GitHub.
2. Go to `Settings` -> `Pages`.
3. Under `Build and deployment`, set `Source` to `Deploy from a branch`.
4. Select branch `main` and folder `/docs`.
5. Save and wait for GitHub to publish the site.

The site will be available at:

```text
https://<owner>.github.io/<repo>/
```

For a custom domain, add the domain in the same Pages settings screen. After choosing the domain, add a `docs/CNAME` file containing only that domain.

## Documentation

Start with [docs/README.md](docs/README.md). Korean versions use the `.ko.md` suffix and are linked from each English document.

## License

MIT
