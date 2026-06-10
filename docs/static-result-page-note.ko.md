# 정적 결과 페이지 노트

[English](static-result-page-note.md)

기록일: `2026-06-09`

공개 정리일: `2026-06-10`

`docs/index.html`은 GitHub Pages용 정적 실험/결과 산출물입니다. 활성 제품 랜딩 페이지가 아니라 과거 연구 페이지로 다루는 것이 안전합니다.

## 공개 포지셔닝

- 상태: 실험용 연구 프로토타입.
- 테스트 상태: 로컬 벤치마크 실행 완료.
- 유지보수: 별도 명시가 없다면 적극 유지보수 중이 아님.
- 의도한 용도: 연구 참고와 로컬 재현.
- 의도하지 않은 용도: 운영 프록시, 호스팅 서비스 주장, 홍보성 포지셔닝.

## 안전한 벤치마크 문구

```text
In a 2026-06-08 Ollama benchmark run, translating Korean prompts into English before the main LLM call reduced prompt tokens by about 11.4% on average across 60 Korean/English prompt-pair comparisons.
```

지표 옆에는 한계를 함께 둡니다.

```text
This result reflects the tested model, prompts, repeat levels, and measurement setup. Total-token savings were smaller and less stable because generated output length varied.
```

## 피해야 할 주장

- 모든 요청에서 총 토큰 사용량이 줄어든다.
- 한국어 프롬프트는 영어 변환 후 항상 큰 비용 절감을 만든다.
- PolyHarness는 운영 준비가 끝났다.
- 이 벤치마크가 다른 모델이나 데이터셋의 절감을 예측한다.

## 페이지에 남길 내용

- 테스트한 파이프라인: 한국어 입력 -> 로컬 번역/압축 -> 영어 프롬프트 -> 메인 LLM -> 선택적 한국어 역번역.
- 측정된 벤치마크 결과와 날짜.
- 프롬프트 토큰 절감과 총 토큰 절감의 차이.
- 알려진 한계와 비목표.

저장소가 커진다면 `docs/index.html`을 홍보 문구로 확장하기보다 짧은 문서 페이지나 예시 리포트로 대체하는 편이 좋습니다.
