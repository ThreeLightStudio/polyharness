import json
import logging
import os
import re

import httpx

logger = logging.getLogger("polyharness.translator")

KOREAN_RE = re.compile(r"[ㄱ-ㅎㅏ-ㅣ가-힣]")

MOCK_KO_TO_EN = {
    "알고리즘을 리팩토링해줘": "Refactor the algorithm to improve its efficiency.",
    "레거시 코드를 요약해줘": "Summarize this legacy codebase and identify technical debt.",
    "이 디렉토리의 파일 구조를 분석해줘": "Analyze the file structure and contents of this directory.",
    "이번 주말에 친구 두 명과 서울에서 비 오는 날에도 할 수 있는 하루 일정을 짜줘. 예산은 1인당 5만원이고, 너무 붐비는 곳은 피하고 싶어. 점심 메뉴, 이동 동선, 대화가 어색하지 않게 할 활동까지 포함해서 추천해줘.": "Plan a one-day itinerary in Seoul this weekend for me and two friends that works even if it rains. Our budget is 50,000 KRW per person, and we want to avoid very crowded places. Include lunch options, the route, and activities that help keep the conversation from feeling awkward.",
    "안녕": "Hello",
    "테스트": "Test",
}

MOCK_EN_TO_KO = {
    "Refactor the algorithm to improve its efficiency.": "알고리즘의 효율성을 개선하기 위해 리팩토링해 드리겠습니다.",
    "Summarize this legacy codebase and identify technical debt.": "레거시 코드베이스를 요약하고 기술 부채를 식별해 드리겠습니다.",
    "Analyze the file structure and contents of this directory.": "이 디렉토리의 파일 구조와 내용을 분석해 드리겠습니다.",
    "Sure. Here is a relaxed rainy-day Seoul itinerary:\n\n| Time | Plan | Budget |\n| --- | --- | --- |\n| 11:30 | Quiet lunch near Anguk | 15,000 KRW |\n| 13:00 | Museum or bookstore visit | 10,000 KRW |\n| 15:30 | Cafe conversation game | 12,000 KRW |\n\nKeep the route short, avoid peak subway transfers, and choose activities that give everyone something easy to talk about.": "좋아요. 비 오는 날에도 무리 없이 즐길 수 있는 서울 하루 일정을 정리해드릴게요.\n\n| 시간 | 일정 | 예산 |\n| --- | --- | --- |\n| 11:30 | 안국 근처 조용한 점심 | 15,000원 |\n| 13:00 | 미술관 또는 서점 방문 | 10,000원 |\n| 15:30 | 카페에서 대화형 활동 | 12,000원 |\n\n동선은 짧게 잡고, 붐비는 환승은 피하고, 자연스럽게 대화가 이어질 수 있는 활동을 고르는 구성이 좋습니다.",
    "Hello": "안녕하세요",
    "Test": "테스트",
}


class TranslationSafetyError(RuntimeError):
    """Raised when a translation is unsafe to forward to the remote LLM."""


def contains_korean(text: str) -> bool:
    return bool(KOREAN_RE.search(text or ""))


def split_code_blocks(text: str):
    pattern = re.compile(r"(```.*?```)", re.DOTALL)
    return pattern.split(text)


def strip_reasoning(text: str) -> str:
    cleaned = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL | re.IGNORECASE)
    cleaned = re.sub(
        r"(?is)\bthinking\.\.\..*?(?:\.\.\.done thinking\.|done thinking\.)",
        "",
        cleaned,
    )
    return cleaned.strip()


def strip_wrapping_quotes(text: str) -> str:
    cleaned = text.strip()
    if (cleaned.startswith('"') and cleaned.endswith('"')) or (
        cleaned.startswith("'") and cleaned.endswith("'")
    ):
        return cleaned[1:-1].strip()
    return cleaned


def extract_translation(text: str) -> str:
    cleaned = strip_wrapping_quotes(strip_reasoning(text))

    try:
        parsed = json.loads(cleaned)
        if isinstance(parsed, dict) and isinstance(parsed.get("translation"), str):
            cleaned = parsed["translation"].strip()
    except json.JSONDecodeError:
        pass

    cleaned = strip_wrapping_quotes(cleaned)
    cleaned = re.sub(r"^(translation|english|answer)\s*:\s*", "", cleaned, flags=re.I)
    return cleaned.strip()


class Translator:
    def __init__(self):
        self.mode = os.getenv("POLYHARNESS_TRANSLATION_MODE", "mock").lower()
        self.ollama_url = os.getenv("OLLAMA_API_URL", "http://localhost:11434")
        self.ollama_model = os.getenv("OLLAMA_MODEL", "llama3")
        self.ollama_timeout_seconds = float(os.getenv("OLLAMA_TIMEOUT_SECONDS", "300"))
        logger.info(f"Translator initialized in '{self.mode}' mode.")

    async def translate_ko_to_en(self, text: str) -> str:
        if not text.strip():
            return text

        if self.mode == "mock":
            return MOCK_KO_TO_EN.get(text.strip(), f"[Mock EN] {text} (translated)")

        if self.mode == "ollama":
            system_prompt = (
                "You are a strict Korean-to-English translator for an API proxy. "
                "Return only English text that preserves the user's intent, tone, "
                "conversation context, constraints, and important details. "
                "Keep it concise, but do not drop greetings, nuance, or instructions. "
                "Do not answer the request. Do not explain. Do not include Korean. "
                "Do not include reasoning, markdown, labels, quotes, or JSON."
            )
            translated = await self._ollama_chat(system_prompt, text)
            translated = extract_translation(translated)
            if contains_korean(translated):
                raise TranslationSafetyError(
                    "Ollama Korean-to-English translation still contains Korean."
                )
            if not translated:
                raise TranslationSafetyError("Ollama returned an empty English translation.")
            return translated

        return text

    async def translate_en_to_ko_raw(self, text: str) -> str:
        if not text.strip():
            return text

        if self.mode == "mock":
            cleaned_text = text.strip()
            if cleaned_text in MOCK_EN_TO_KO:
                return MOCK_EN_TO_KO[cleaned_text]
            if cleaned_text.startswith("[Mock EN] ") and cleaned_text.endswith(" (translated)"):
                return cleaned_text[10:-13]
            return f"[Mock KO] {cleaned_text} (역번역됨)"

        if self.mode == "ollama":
            system_prompt = (
                "You are a strict English-to-Korean translator. "
                "Return only Korean translation text. Do not explain. "
                "Do not include reasoning, markdown, labels, quotes, or JSON."
            )
            translated = await self._ollama_chat(system_prompt, text)
            return extract_translation(translated)

        return text

    async def translate_en_to_ko(self, text: str) -> str:
        parts = split_code_blocks(text)
        translated_parts = []

        for i, part in enumerate(parts):
            if i % 2 == 0:
                translated_parts.append(await self.translate_en_to_ko_raw(part))
            else:
                translated_parts.append(part)

        return "".join(translated_parts)

    async def _ollama_chat(self, system_prompt: str, text: str) -> str:
        try:
            async with httpx.AsyncClient(timeout=self.ollama_timeout_seconds) as client:
                response = await client.post(
                    f"{self.ollama_url}/api/chat",
                    json={
                        "model": self.ollama_model,
                        "messages": [
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": text},
                        ],
                        "stream": False,
                        "options": {"temperature": 0.0},
                    },
                )

            if response.status_code == 200:
                return response.json()["message"]["content"].strip()

            logger.error(f"Ollama error: status code {response.status_code}")
            raise TranslationSafetyError(f"Ollama returned status {response.status_code}.")
        except TranslationSafetyError:
            raise
        except httpx.ReadTimeout as e:
            logger.error(
                "Ollama translation timed out after %.1fs using model '%s'.",
                self.ollama_timeout_seconds,
                self.ollama_model,
            )
            raise TranslationSafetyError(
                f"Ollama translation timed out after {self.ollama_timeout_seconds:.1f}s."
            ) from e
        except Exception as e:
            logger.error(f"Failed to connect to Ollama: {str(e)}")
            raise TranslationSafetyError("Failed to connect to Ollama.") from e
