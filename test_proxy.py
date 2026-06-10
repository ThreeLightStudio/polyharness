import sys
import httpx
import re
import asyncio

PROXY_URL = "http://127.0.0.1:8000"

def contains_korean(text: str) -> bool:
    return bool(re.search(r'[ㄱ-ㅎㅏ-ㅣ가-힣]', text))

def has_markdown_table(text: str) -> bool:
    return "|" in text and "---" in text

def print_result(step_name: str, status: bool, detail: str = ""):
    green = "\033[92m"
    red = "\033[91m"
    reset = "\033[0m"
    
    if status:
        print(f"  {green}[PASS]{reset} {step_name}")
        if detail:
            print(f"         └─ {detail}")
    else:
        print(f"  {red}[FAIL]{reset} {step_name}")
        if detail:
            print(f"         └─ Error: {detail}")

async def run_tests():
    print("=" * 80)
    print(" PolyHarness Pipeline Integrity Verification Tool")
    print("=" * 80)
    
    # 0단계: 프록시 서버 활성화 체크 (Ping)
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(f"{PROXY_URL}/")
            if response.status_code != 200:
                print(f"[ERROR] Proxy server is not healthy. Status code: {response.status_code}")
                return
        except Exception as e:
            print("[ERROR] Could not connect to PolyHarness proxy server.")
            print("        Please make sure the proxy server is running: ")
            print("        Command: uvicorn proxy.main:app --host 127.0.0.1 --port 8000")
            print(f"        (Details: {str(e)})")
            return
            
    print(f"Connected to PolyHarness proxy server ({PROXY_URL}).")
    print("Sending test request (Original Korean Prompt)...")
    
    test_prompt = "이번 주말에 친구 두 명과 서울에서 비 오는 날에도 할 수 있는 하루 일정을 짜줘. 예산은 1인당 5만원이고, 너무 붐비는 곳은 피하고 싶어. 점심 메뉴, 이동 동선, 대화가 어색하지 않게 할 활동까지 포함해서 추천해줘."
    print(f"Original Prompt: \"{test_prompt}\"\n")
    
    # 1단계: 테스트 요청 전송 (OpenAI 규격)
    payload = {
        "model": "gpt-4-turbo",
        "messages": [
            {"role": "user", "content": test_prompt}
        ],
        "temperature": 0.7
    }
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            resp = await client.post(f"{PROXY_URL}/v1/chat/completions", json=payload)
        except Exception as e:
            print(f"[ERROR] Failed to send request to proxy completions endpoint: {str(e)}")
            return
            
        if resp.status_code != 200:
            print(f"[FAIL] Server returned status code {resp.status_code}")
            print(f"Response text: {resp.text}")
            return
            
        resp_data = resp.json()
        final_answer = resp_data["choices"][0]["message"]["content"]
        
    print("Response received successfully. Fetching pipeline debug logs...")
    
    # 2단계: 디버그 로그 데이터 가져오기
    async with httpx.AsyncClient() as client:
        debug_resp = await client.get(f"{PROXY_URL}/v1/polyharness/debug")
        debug_data = debug_resp.json()
        
    logs = debug_data.get("logs", [])
    if not logs:
        print("[FAIL] No debug logs found on the proxy server.")
        return
        
    # 가장 최근 로그
    last_log = logs[0]
    
    print("\n" + "-" * 50)
    print(" VERIFICATION REPORT")
    print("-" * 50)
    
    # 검증 1: 최초 요청 (한글이어야 함)
    orig_prompt = last_log.get("original_prompt", "")
    is_orig_ko = contains_korean(orig_prompt)
    print_result(
        "Step 1: Original Request Inspection",
        is_orig_ko and orig_prompt == test_prompt,
        f"Prompt: \"{orig_prompt}\" (Contains Korean: {is_orig_ko})"
    )
    
    # 검증 2: 로컬 SLM 번역 (영어여야 하며 한글이 없어야 함)
    trans_prompt = last_log.get("translated_prompt", "")
    is_trans_en_only = not contains_korean(trans_prompt)
    print_result(
        "Step 2: On-Device Compressed English Translation",
        is_trans_en_only and len(trans_prompt) > 0,
        f"Translated: \"{trans_prompt}\" (Korean Clean: {is_trans_en_only})"
    )
    
    # 검증 3: 원격 LLM 전송 페이로드 확인 (한글 완전 제거 여부)
    is_clean_payload = last_log.get("is_clean_english", False)
    print_result(
        "Step 3: Outgoing Payload Integrity Check",
        is_clean_payload,
        "No Korean character found in the outgoing payloads to remote server" if is_clean_payload else "Korean leak detected in outgoing payloads!"
    )
    
    # 검증 4: 원격 LLM 응답 (한글이 없는 영어 및 코드 블록이어야 함)
    raw_response = last_log.get("raw_response", "")
    is_raw_en_only = not contains_korean(raw_response)
    has_table_in_raw = has_markdown_table(raw_response)
    print_result(
        "Step 4: Raw Remote LLM Response (EN & Structured Chat Answer)",
        is_raw_en_only and has_table_in_raw,
        f"Contains markdown table: {has_table_in_raw}, English only: {is_raw_en_only}"
    )
    
    # 검증 5: 최종 반환 응답 (한글 역번역 완료 및 코드 블록 원본 보존 여부)
    detranslated_response = last_log.get("detranslated_response", "")
    is_detrans_ko = contains_korean(detranslated_response)
    
    # 코드 블록 추출 및 비교
    raw_has_table = has_markdown_table(raw_response)
    detrans_has_table = has_markdown_table(detranslated_response)
    
    table_structure_preserved = (raw_has_table == detrans_has_table)
    
    print_result(
        "Step 5: Local Detranslation and Structured Answer Preservation",
        is_detrans_ko and table_structure_preserved,
        f"Translated back to Korean: {is_detrans_ko}, Table structure preserved: {table_structure_preserved}"
    )
    
    print("-" * 50)
    final_success = (
        is_orig_ko
        and is_trans_en_only
        and is_clean_payload
        and is_raw_en_only
        and has_table_in_raw
        and is_detrans_ko
        and table_structure_preserved
    )
    
    if final_success:
        print("\033[92mSUCCESS: PolyHarness mock pipeline verification completed.\033[0m")
    else:
        print("\033[91mFAILURE: One or more pipeline stages failed verification. See logs above.\033[0m")
    print("=" * 80)

if __name__ == "__main__":
    asyncio.run(run_tests())
