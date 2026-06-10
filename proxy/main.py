import os
from datetime import datetime
from typing import List, Dict, Any, Optional
from fastapi import FastAPI, Request, HTTPException, status
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import httpx
import logging
from pydantic import BaseModel

import re
from proxy.translator import TranslationSafetyError, Translator

# 로그 설정
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("polyharness.proxy")

app = FastAPI(
    title="PolyHarness Proxy Server",
    description="Local Harness Proxy for Korean token compression and detranslation",
    version="1.0.0"
)

# CORS 허용
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Translator 인스턴스 생성
translator = Translator()

# 최근 처리 기록을 보관하기 위한 메모리 버퍼
DEBUG_LOGS: List[Dict[str, Any]] = []
MAX_DEBUG_LOGS = 50

# 한글 포함 여부 체크용 함수 (정규식)
def contains_korean(text: str) -> bool:
    return bool(re.search(r'[ㄱ-ㅎㅏ-ㅣ가-힣]', text))

# OpenAI 규격의 요청 바디 정의 (최소 사양)
class ChatMessage(BaseModel):
    role: str
    content: str

class ChatCompletionRequest(BaseModel):
    model: str
    messages: List[ChatMessage]
    temperature: Optional[float] = 1.0
    stream: Optional[bool] = False

# Mock LLM이 제공할 가상 영어 응답 정의
MOCK_LLM_RESPONSES = {
    "Refactor the algorithm to improve its efficiency.": 
        "Here is the refactored code to improve efficiency:\n```python\ndef bubble_sort(arr):\n    n = len(arr)\n    for i in range(n):\n        swapped = False\n        for j in range(0, n-i-1):\n            if arr[j] > arr[j+1]:\n                arr[j], arr[j+1] = arr[j+1], arr[j]\n                swapped = True\n        if not swapped:\n            break\n    return arr\n```\nIt reduces unnecessary passes if the array is already sorted.",
        
    "Summarize this legacy codebase and identify technical debt.":
        "Here is the summary of the legacy codebase:\n1. Outdated libraries used.\n2. High cognitive complexity in core handlers.\n3. Lack of automated unit tests.\nWe should rewrite the core logic.",
        
    "Analyze the file structure and contents of this directory.":
        "Here is the analysis of the directory:\n- `proxy/`: Contains server and translation code.\n- `docs/index.html`: Static experiment report for GitHub Pages.\n- `test_proxy.py`: Auto-verification script.",
        
    "Hello": "Hello! How can I help you today?",
    "Plan a one-day itinerary in Seoul this weekend for me and two friends that works even if it rains. Our budget is 50,000 KRW per person, and we want to avoid very crowded places. Include lunch options, the route, and activities that help keep the conversation from feeling awkward.": "Sure. Here is a relaxed rainy-day Seoul itinerary:\n\n| Time | Plan | Budget |\n| --- | --- | --- |\n| 11:30 | Quiet lunch near Anguk | 15,000 KRW |\n| 13:00 | Museum or bookstore visit | 10,000 KRW |\n| 15:30 | Cafe conversation game | 12,000 KRW |\n\nKeep the route short, avoid peak subway transfers, and choose activities that give everyone something easy to talk about.",
    "Test": "This is a successful mock test run."
}

def get_mock_llm_response(prompt: str) -> str:
    prompt_clean = prompt.strip()
    if prompt_clean in MOCK_LLM_RESPONSES:
        return MOCK_LLM_RESPONSES[prompt_clean]
    # 매치되는 게 없으면 동적으로 가상 영어 응답 반환
    return f"Here is the response for your query:\n[Mock LLM Output] This is the remote LLM response for query: '{prompt}'."

@app.get("/")
async def root():
    return {
        "status": "online",
        "service": "PolyHarness Proxy",
        "translation_mode": translator.mode,
        "debug_logs_count": len(DEBUG_LOGS)
    }

@app.get("/v1/polyharness/debug")
async def get_debug_logs():
    """최근 처리된 번역 파이프라인의 디버그 로그 데이터 반환"""
    return {
        "status": "success",
        "logs": DEBUG_LOGS
    }

@app.post("/v1/chat/completions")
async def chat_completions(request: Request):
    """OpenAI API 규격의 채팅 완성 엔드포인트 가로채기"""
    try:
        req_json = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON body")
    
    # 1단계: 원본 요청 파싱 및 한글 분석
    messages = req_json.get("messages", [])
    if not messages:
        raise HTTPException(status_code=400, detail="No messages provided")
    
    # 마지막 유저 메시지 추출
    last_user_idx = -1
    for i in range(len(messages) - 1, -1, -1):
        if messages[i].get("role") == "user":
            last_user_idx = i
            break
            
    if last_user_idx == -1:
        raise HTTPException(status_code=400, detail="No user message found in chat context")
        
    original_prompt = messages[last_user_idx].get("content", "")
    original_prompt_has_korean = contains_korean(original_prompt)

    # 2단계: 한국어 ➔ 영어 압축 번역 진행
    translated_prompt = original_prompt
    if original_prompt_has_korean:
        try:
            translated_prompt = await translator.translate_ko_to_en(original_prompt)
        except TranslationSafetyError as e:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"Unsafe local translation: {str(e)}",
            ) from e
        # 요청 페이로드 수정 (영문으로 대체)
        req_json["messages"][last_user_idx]["content"] = translated_prompt
    
    # 3단계: 원격 LLM 발송 페이로드 무결성 검증 (한글 완전 제거 여부)
    is_clean_english = True
    outgoing_payload_str = str(req_json)
    if contains_korean(outgoing_payload_str):
        is_clean_english = False
        logger.warning("[WARNING] Outgoing payload still contains Korean characters!")
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Unsafe outgoing payload: Korean text remains after local translation.",
        )
    
    # 4단계: 원격 LLM 추론 수행 (또는 Mock LLM)
    raw_response_text = ""
    remote_mode = os.getenv("POLYHARNESS_REMOTE_LLM", "mock").lower()
    api_key = os.getenv("OPENAI_API_KEY")
    
    # 만약 REAL_LLM 모드이고 API Key가 존재한다면 실제 원격 API 호출
    if remote_mode == "real" and api_key:
        try:
            logger.info("Sending requests to Remote LLM...")
            # 헤더 복사
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            }
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    "https://api.openai.com/v1/chat/completions",
                    json=req_json,
                    headers=headers
                )
                if response.status_code == 200:
                    res_data = response.json()
                    raw_response_text = res_data["choices"][0]["message"]["content"]
                else:
                    logger.error(f"Remote LLM returned error code {response.status_code}: {response.text}")
                    raise HTTPException(
                        status_code=response.status_code, 
                        detail=f"Remote LLM Error: {response.text}"
                    )
        except Exception as e:
            logger.error(f"Remote LLM connection failed: {str(e)}")
            raise HTTPException(
                status_code=502, 
                detail=f"Bad Gateway: Failed to connect to Remote LLM: {str(e)}"
            )
    elif remote_mode == "ollama":
        try:
            logger.info("Sending requests to local Ollama main LLM...")
            ollama_url = os.getenv("OLLAMA_API_URL", "http://localhost:11434")
            ollama_model = os.getenv("OLLAMA_MAIN_MODEL", os.getenv("OLLAMA_MODEL", "llama3"))
            ollama_timeout_seconds = float(os.getenv("OLLAMA_TIMEOUT_SECONDS", "300"))
            async with httpx.AsyncClient(timeout=ollama_timeout_seconds) as client:
                response = await client.post(
                    f"{ollama_url}/api/chat",
                    json={
                        "model": ollama_model,
                        "messages": req_json["messages"],
                        "stream": False,
                        "options": {"temperature": req_json.get("temperature", 0.7)},
                    },
                )
                if response.status_code == 200:
                    raw_response_text = response.json()["message"]["content"]
                else:
                    logger.error(f"Ollama main LLM returned error code {response.status_code}: {response.text}")
                    raise HTTPException(
                        status_code=response.status_code,
                        detail=f"Ollama main LLM Error: {response.text}",
                    )
        except HTTPException:
            raise
        except httpx.ReadTimeout as e:
            logger.error(
                "Ollama main LLM timed out after %.1fs using model '%s'.",
                ollama_timeout_seconds,
                ollama_model,
            )
            raise HTTPException(
                status_code=502,
                detail=f"Bad Gateway: Ollama main LLM timed out after {ollama_timeout_seconds:.1f}s.",
            ) from e
        except Exception as e:
            logger.error(f"Ollama main LLM connection failed: {str(e)}")
            raise HTTPException(
                status_code=502,
                detail=f"Bad Gateway: Failed to connect to Ollama main LLM: {str(e)}",
            )
    else:
        # Mock LLM 모드
        raw_response_text = get_mock_llm_response(translated_prompt)
    
    # 5단계: 영문 응답 ➔ 한글 역번역
    detranslation_mode = os.getenv("POLYHARNESS_DETRANSLATE_MODE", "auto").lower()
    if detranslation_mode not in {"auto", "always", "never"}:
        raise HTTPException(
            status_code=400,
            detail="Invalid POLYHARNESS_DETRANSLATE_MODE. Use one of: auto, always, never.",
        )

    should_detranslate = (
        detranslation_mode == "always"
        or (detranslation_mode == "auto" and original_prompt_has_korean)
    )
    if should_detranslate:
        try:
            detranslated_response_text = await translator.translate_en_to_ko(raw_response_text)
        except TranslationSafetyError as e:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"Local detranslation failed: {str(e)}",
            ) from e
    else:
        detranslated_response_text = raw_response_text
    
    # 클라이언트에 돌려줄 가짜(또는 실제 가공된) OpenAI 응답 생성
    if remote_mode == "real" and api_key:
        # 실제 응답인 경우 content 부분만 역번역본으로 바꿔치기
        res_data["choices"][0]["message"]["content"] = detranslated_response_text
        final_response_body = res_data
    else:
        # 가상 응답인 경우 OpenAI 규격의 mock JSON 구조 빌드
        final_response_body = {
            "id": f"chatcmpl-{int(datetime.now().timestamp())}",
            "object": "chat.completion",
            "created": int(datetime.now().timestamp()),
            "model": req_json.get("model", "polyharness-mock-model"),
            "choices": [
                {
                    "index": 0,
                    "message": {
                        "role": "assistant",
                        "content": detranslated_response_text
                    },
                    "finish_reason": "stop"
                }
            ],
            "usage": {
                "prompt_tokens": len(translated_prompt.split()) + 10,
                "completion_tokens": len(raw_response_text.split()) + 10,
                "total_tokens": len(translated_prompt.split()) + len(raw_response_text.split()) + 20
            }
        }

    # 디버그 상세 정보 수집 및 터미널 로깅
    debug_record = {
        "timestamp": datetime.now().isoformat(),
        "original_prompt": original_prompt,
        "original_prompt_has_korean": original_prompt_has_korean,
        "translated_prompt": translated_prompt,
        "is_clean_english": is_clean_english,
        "raw_response": raw_response_text,
        "detranslation_mode": detranslation_mode,
        "detranslation_applied": should_detranslate,
        "detranslated_response": detranslated_response_text
    }
    
    DEBUG_LOGS.insert(0, debug_record)
    if len(DEBUG_LOGS) > MAX_DEBUG_LOGS:
        DEBUG_LOGS.pop()
        
    # 터미널에 아름다운 포맷으로 로깅 출력
    border = "=" * 80
    sub_border = "-" * 80
    logger.info(f"\n{border}\n[POLYHARNESS INTERCEPTED PIPELINE REPORT]\n{sub_border}")
    logger.info(f"[1] Original Korean Prompt:\n    \"{original_prompt}\"")
    logger.info(f"[2] Local SLM Compressed Prompt (EN):\n    \"{translated_prompt}\"")
    
    payload_status = "[PASS] Outgoing payload is 100% clean English." if is_clean_english else "[FAIL] Outgoing payload contains Korean characters!"
    logger.info(f"[3] Outgoing Payload Check:\n    {payload_status}")
    logger.info(f"[4] Raw Remote LLM Response (EN):\n    \"\"\"\n{raw_response_text}\n    \"\"\"")
    logger.info(f"[5] Local SLM Detranslated Response (KO) [structured answer preserved]:\n    \"\"\"\n{detranslated_response_text}\n    \"\"\"")
    logger.info(f"\n{border}")

    return JSONResponse(content=final_response_body)
