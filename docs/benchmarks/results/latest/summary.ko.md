# Ollama 토큰 벤치마크 요약

[English](summary.md)

생성 시각: `2026-06-08T23:20:29`

- Raw calls: `120`
- 페어 비교: `60`
- 평균 프롬프트 토큰 절감률: `11.4%`
- 중앙값 프롬프트 토큰 절감률: `11.27%`
- 평균 총 토큰 절감률: `7.33%`

## 프롬프트 절감률 최고 사례

- Case: `new_manager_onboarding`
- Repeat: `6`
- 절감률: `25.48%`
- 한국어 프롬프트 토큰: `1083`
- 영어 프롬프트 토큰: `807`

## 프롬프트 절감률 최저 사례

- Case: `book_club_launch`
- Repeat: `1`
- 절감률: `1.71%`
- 한국어 프롬프트 토큰: `175`
- 영어 프롬프트 토큰: `172`

## 참고

이 요약은 공개용으로 압축한 스냅샷입니다. 전체 케이스별 표는 `paired-results.csv`, 모든 Ollama 호출 기록은 `raw-results.jsonl`을 확인하세요.

주요 지표는 프롬프트 토큰 절감률입니다.

```text
1 - (english_prompt_eval_count / korean_prompt_eval_count)
```

총 토큰 절감률은 참고용입니다. 생성 출력 길이는 달라질 수 있으므로 보장된 절감으로 해석하면 안 됩니다.
