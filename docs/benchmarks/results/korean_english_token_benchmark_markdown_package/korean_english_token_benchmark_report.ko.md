# 한글 / 영어 동일 작업 기준 에이전트 토큰 소모량 비교 결과 보고서

[English](korean_english_token_benchmark_report.md)

> 자료: `paired-results.csv`, `raw-results.jsonl`, `summary.md`  
> 분석 기준: 동일 작업을 한글과 영어로 각각 실행한 paired comparison  
> 데이터 생성 시각: `2026-06-08T23:20:29`

## 1. Executive Summary

동일 작업을 한글과 영어로 각각 실행한 60개 페어 비교에서, 영어 입력은 프롬프트 토큰 기준으로 일관되게 더 적은 토큰을 사용했습니다. 평균 프롬프트 토큰 절감률은 **11.40%**, 중앙값은 **11.27%**, 합산 기준 절감률은 **11.41%**입니다.

총 토큰 기준 절감률은 평균 **7.33%**로 프롬프트 토큰 절감률보다 낮습니다. 총 토큰은 입력 프롬프트뿐 아니라 모델이 생성한 출력 길이까지 포함하기 때문입니다. 실제로 영어 프롬프트는 60개 페어 모두에서 입력 토큰을 줄였지만, 총 토큰 기준으로는 **8개 페어**에서 영어 총 토큰이 한글보다 많았습니다.

운영 관점의 핵심 결론은 다음과 같습니다.

- 입력 토큰 비용 최적화가 목적이라면 영어 프롬프트 전환 효과는 매우 안정적입니다.
- 총 호출 비용 최적화가 목적이라면 언어 전환만으로는 부족하며, 출력 길이 제어와 응답 포맷 고정이 함께 필요합니다.
- 업무형·비즈니스형 작업에서는 영어 전환 효과가 상대적으로 크게 나타났습니다.
- 일부 생활형·커뮤니티형 작업에서는 출력 길이 증가로 총 토큰 절감률이 낮아지거나 역전되었습니다.

## 2. 분석 범위와 산식

- 분석 단위: **20개 작업 × 3개 반복 수준(repeat 1/3/6) = 60개 한글/영어 페어 비교**
- 원천 호출 수: 언어별 60개씩, 총 **120개 raw call**
- 사용 모델: `gemma4:26b-a4b-it-q4_K_M`
- 주요 지표: `prompt_eval_count`, `total_tokens`, `output_tokens = total_tokens - prompt_eval_count`
- 절감률 해석: 절감률이 양수이면 영어가 한글보다 토큰을 적게 사용했다는 뜻입니다.

| 지표 | 계산식 |
| --- | --- |
| 프롬프트 토큰 절감률 | `(ko_prompt_eval_count - en_prompt_eval_count) / ko_prompt_eval_count × 100` |
| 총 토큰 절감률 | `(ko_total_tokens - en_total_tokens) / ko_total_tokens × 100` |
| 출력 토큰 절감률 | `((ko_total - ko_prompt) - (en_total - en_prompt)) / (ko_total - ko_prompt) × 100` |

## 3. 핵심 지표

| 지표                           | 결과        |
|:-------------------------------|:------------|
| Raw calls                      | 120         |
| Paired comparisons             | 60          |
| 작업 수 / 카테고리 수          | 20개 / 15개 |
| 평균 프롬프트 토큰 절감률      | 11.40%      |
| 중앙값 프롬프트 토큰 절감률    | 11.27%      |
| 합산 기준 프롬프트 토큰 절감률 | 11.41%      |
| 평균 총 토큰 절감률            | 7.33%       |
| 중앙값 총 토큰 절감률          | 7.31%       |
| 합산 기준 총 토큰 절감률       | 7.61%       |
| 평균 출력 토큰 절감률          | 6.28%       |
| 합산 기준 출력 토큰 절감률     | 6.46%       |
| 프롬프트 토큰 절감 발생        | 60/60 페어  |
| 총 토큰 절감 발생              | 52/60 페어  |
| 총 토큰 역전 발생              | 8/60 페어   |

## 4. 전체 결과 해석

전체 프롬프트 토큰 합계는 한글 **40,480개**, 영어 **35,860개**로, 영어가 **4,620개** 적었습니다. 합산 기준 프롬프트 토큰 절감률은 **11.41%**입니다.

전체 총 토큰 합계는 한글 **175,057개**, 영어 **161,741개**로, 영어가 **13,316개** 적었습니다. 합산 기준 총 토큰 절감률은 **7.61%**입니다.

출력 토큰만 분리하면 한글 **134,577개**, 영어 **125,881개**이며, 합산 기준 영어 출력 토큰 절감률은 **6.46%**입니다. 다만 출력 토큰은 모델의 응답 스타일과 생성 길이에 따라 변동성이 큽니다.

## 5. 반복 배수별 분석

반복 배수 1, 3, 6에서 평균 프롬프트 토큰 절감률은 각각 **11.24%**, **11.41%**, **11.56%**였습니다. 반복 배수가 커져도 프롬프트 절감률이 크게 흔들리지 않았습니다.

|   repeat |   n | 평균 Prompt 절감률   | 중앙값 Prompt 절감률   | 평균 Total 절감률   | 중앙값 Total 절감률   |   평균 KO Prompt |   평균 EN Prompt |   평균 Prompt 차이 |   평균 KO Total |   평균 EN Total |   평균 Total 차이 |
|---------:|----:|:---------------------|:-----------------------|:--------------------|:----------------------|-----------------:|-----------------:|-------------------:|----------------:|----------------:|------------------:|
|        1 |  20 | 11.24%               | 11.11%                 | 4.94%               | 6.24%                 |            206.6 |            183.5 |               23.1 |          2468.1 |          2344.2 |             123.8 |
|        3 |  20 | 11.41%               | 11.29%                 | 9.20%               | 10.47%                |            610.8 |            541.5 |               69.3 |          2855.6 |          2588.8 |             266.9 |
|        6 |  20 | 11.56%               | 11.44%                 | 7.85%               | 8.00%                 |           1206.6 |           1068   |              138.6 |          3429.2 |          3154.1 |             275.1 |

## 6. 작업별 차이

프롬프트 토큰 절감률이 가장 큰 단일 비교는 `new_manager_onboarding` / repeat 6로 **25.48%**였습니다. 가장 작은 단일 비교는 `book_club_launch` / repeat 1로 **1.71%**였습니다.

### 6.1 프롬프트 토큰 절감률 상위 작업

| case_id                  | category       | 평균 Prompt 절감률   | 평균 Total 절감률   | 평균 Output 절감률   |
|:-------------------------|:---------------|:---------------------|:--------------------|:---------------------|
| new_manager_onboarding   | work_chat      | 25.12%               | 13.43%              | 10.84%               |
| small_cafe_marketing     | business_chat  | 21.20%               | 15.37%              | 14.44%               |
| student_exam_plan        | education_chat | 16.36%               | 6.61%               | 4.39%                |
| workplace_conflict       | advice_chat    | 14.94%               | 9.34%               | 7.70%                |
| product_feedback_summary | product_chat   | 13.90%               | 14.04%              | 13.36%               |

### 6.2 프롬프트 토큰 절감률 하위 작업

| case_id                  | category       | 평균 Prompt 절감률   | 평균 Total 절감률   | 평균 Output 절감률   |
|:-------------------------|:---------------|:---------------------|:--------------------|:---------------------|
| book_club_launch         | community_chat | 1.74%                | -1.71%              | -1.98%               |
| home_office_setup        | life_chat      | 3.91%                | 2.91%               | 2.50%                |
| career_change_reflection | career_chat    | 4.21%                | 2.80%               | 2.05%                |
| solo_founder_weekly_plan | startup_chat   | 6.31%                | 11.47%              | 13.03%               |
| housing_decision         | decision_chat  | 6.56%                | 14.45%              | 17.20%               |

### 6.3 총 토큰 절감률 상위 작업

| case_id                  | category      | 평균 Prompt 절감률   | 평균 Total 절감률   | 평균 Output 절감률   |
|:-------------------------|:--------------|:---------------------|:--------------------|:---------------------|
| small_cafe_marketing     | business_chat | 21.20%               | 15.37%              | 14.44%               |
| housing_decision         | decision_chat | 6.56%                | 14.45%              | 17.20%               |
| product_feedback_summary | product_chat  | 13.90%               | 14.04%              | 13.36%               |
| new_manager_onboarding   | work_chat     | 25.12%               | 13.43%              | 10.84%               |
| solo_founder_weekly_plan | startup_chat  | 6.31%                | 11.47%              | 13.03%               |

### 6.4 총 토큰 절감률 하위 작업

| case_id                  | category       | 평균 Prompt 절감률   | 평균 Total 절감률   | 평균 Output 절감률   |
|:-------------------------|:---------------|:---------------------|:--------------------|:---------------------|
| meal_prep_for_parents    | family_chat    | 10.92%               | -7.05%              | -11.16%              |
| book_club_launch         | community_chat | 1.74%                | -1.71%              | -1.98%               |
| family_trip_planning     | travel_chat    | 9.58%                | -0.94%              | -4.90%               |
| career_change_reflection | career_chat    | 4.21%                | 2.80%               | 2.05%                |
| home_office_setup        | life_chat      | 3.91%                | 2.91%               | 2.50%                |

상위 작업은 `new_manager_onboarding`, `small_cafe_marketing`처럼 영어 표현이 상대적으로 압축적으로 토큰화되는 업무형·비즈니스형 프롬프트가 많았습니다. 반면 `book_club_launch`, `home_office_setup`, `career_change_reflection`은 한글과 영어 프롬프트 토큰 차이가 작았습니다.

## 7. 프롬프트 절감률과 총 토큰 절감률의 관계

프롬프트 절감률과 총 토큰 절감률의 상관계수는 **0.40**입니다. 방향성은 같지만 강한 일대일 관계는 아니며, 이는 총 토큰이 입력 토큰뿐 아니라 생성 출력 토큰까지 포함하기 때문입니다.

따라서 관리 지표를 다음과 같이 분리하는 것이 좋습니다.

- 입력 비용 최적화: prompt tokens를 중심으로 관리
- 전체 호출 비용 최적화: prompt tokens와 output/completion tokens를 분리해 관리
- 운영 안정화: 출력 길이 제한, 응답 스키마 고정, 불필요한 설명 금지 지시를 함께 적용

### 7.1 총 토큰 역전 사례

총 토큰 기준으로 영어가 더 많이 사용된 비교는 **8개**였습니다. 모두 프롬프트 토큰은 영어가 적었지만, 영어 출력 토큰이 더 길어지면서 총량이 역전된 사례입니다.

| case_id                  |   repeat | Prompt 절감률   | Total 절감률   | Output 절감률   |   KO Total |   EN Total |
|:-------------------------|---------:|:----------------|:---------------|:----------------|-----------:|-----------:|
| meal_prep_for_parents    |        1 | 10.75%          | -11.54%        | -13.40%         |       2418 |       2697 |
| meal_prep_for_parents    |        3 | 10.93%          | -8.42%         | -13.01%         |       2862 |       3103 |
| book_club_launch         |        1 | 1.71%           | -6.94%         | -7.64%          |       2349 |       2512 |
| family_trip_planning     |        6 | 9.68%           | -4.03%         | -12.10%         |       3846 |       4001 |
| book_club_launch         |        3 | 1.74%           | -1.23%         | -1.92%          |       2754 |       2788 |
| meal_prep_for_parents    |        6 | 11.08%          | -1.19%         | -7.06%          |       3350 |       3390 |
| family_trip_planning     |        3 | 9.58%           | -0.71%         | -3.85%          |       3081 |       3103 |
| career_change_reflection |        6 | 4.27%           | -0.03%         | -2.32%          |       3239 |       3240 |

## 8. 카테고리별 결과

카테고리별로는 business_chat, work_chat, advice_chat, education_chat에서 프롬프트 토큰 절감률이 높았습니다. 다만 카테고리별 표본 수가 작기 때문에 방향성 판단용으로 해석하는 것이 적절합니다.

| category          |   n | 평균 Prompt 절감률   | 중앙값 Prompt 절감률   | 평균 Total 절감률   | 평균 Output 절감률   |
|:------------------|----:|:---------------------|:-----------------------|:--------------------|:---------------------|
| business_chat     |   3 | 21.20%               | 21.21%                 | 15.37%              | 14.44%               |
| work_chat         |   6 | 19.49%               | 19.41%                 | 12.43%              | 10.66%               |
| advice_chat       |   3 | 14.94%               | 14.95%                 | 9.34%               | 7.70%                |
| education_chat    |   6 | 14.78%               | 14.75%                 | 8.00%               | 6.27%                |
| product_chat      |   3 | 13.90%               | 13.91%                 | 14.04%              | 13.36%               |
| family_chat       |   6 | 11.67%               | 11.64%                 | -1.67%              | -4.98%               |
| relationship_chat |   3 | 11.10%               | 11.11%                 | 9.81%               | 9.88%                |
| daily_chat        |   3 | 10.82%               | 10.82%                 | 6.68%               | 5.07%                |
| travel_chat       |   3 | 9.58%                | 9.58%                  | -0.94%              | -4.90%               |
| life_chat         |   6 | 7.68%                | 7.62%                  | 4.35%               | 3.35%                |
| finance_chat      |   3 | 7.48%                | 7.49%                  | 10.34%              | 11.52%               |
| community_chat    |   6 | 7.33%                | 7.24%                  | 3.50%               | 2.81%                |
| decision_chat     |   3 | 6.56%                | 6.56%                  | 14.45%              | 17.20%               |
| startup_chat      |   3 | 6.31%                | 6.32%                  | 11.47%              | 13.03%               |
| career_chat       |   3 | 4.21%                | 4.21%                  | 2.80%               | 2.05%                |

## 9. 운영 시사점과 권장 사항

1. **입력 토큰 비용 최적화가 목표라면 영어 프롬프트 사용 또는 영어 중간 표현 사용을 우선 검토합니다.** 본 데이터에서는 60개 비교 전부에서 영어 프롬프트 토큰이 더 적었습니다.
2. **총 호출 비용을 줄이려면 언어 전환만으로는 충분하지 않습니다.** 응답 형식 고정, 분량 제한, 불필요한 설명 금지, JSON/표 등 출력 스키마 지정이 함께 필요합니다.
3. **업무형·비즈니스형 작업을 우선 적용 후보로 삼는 것이 좋습니다.** 특히 `new_manager_onboarding`, `small_cafe_marketing`, `product_feedback_summary`는 프롬프트 및 총 토큰 절감이 모두 좋았습니다.
4. **총 토큰 역전 또는 낮은 절감이 확인된 작업은 출력 길이 제어 프롬프트를 먼저 보강해야 합니다.** `meal_prep_for_parents`, `family_trip_planning`, `book_club_launch`가 대표 사례입니다.
5. **실서비스 적용 전에는 대표 태스크별 A/B 테스트를 추가로 수행해야 합니다.** prompt tokens와 output tokens를 분리해 모니터링하는 구성이 필요합니다.

## 10. 한계와 추가 검증 과제

- 본 결과는 업로드된 벤치마크 데이터와 사용 모델에 대한 관찰 결과입니다. 다른 모델, 토크나이저, 시스템 프롬프트에서는 절감률이 달라질 수 있습니다.
- 총 토큰은 모델이 생성한 응답 길이의 영향을 받기 때문에, 동일 의미의 작업이라도 생성 스타일 차이에 따라 변동성이 큽니다.
- 각 작업은 3개 반복 수준으로 구성되어 있어 프롬프트 토큰 경향성은 안정적으로 보이나, 통계적 일반화를 위해서는 더 다양한 업무 유형과 반복 샘플이 필요합니다.
- 정확한 비용 환산을 위해서는 실제 과금 단가, 입력/출력 토큰 단가 차이, 캐시 적용 여부를 추가로 반영해야 합니다.

## Appendix A. 작업별 평균 상세표

| case_id                      | category          | 평균 Prompt 절감률   | 평균 Total 절감률   | 평균 Output 절감률   |   평균 KO Prompt |   평균 EN Prompt |   평균 Prompt 차이 |   평균 KO Total |   평균 EN Total |   평균 Total 차이 |
|:-----------------------------|:------------------|:---------------------|:--------------------|:---------------------|-----------------:|-----------------:|-------------------:|----------------:|----------------:|------------------:|
| new_manager_onboarding       | work_chat         | 25.12%               | 13.43%              | 10.84%               |            606   |            452.7 |              153.3 |          2870.3 |          2470.3 |             400   |
| small_cafe_marketing         | business_chat     | 21.20%               | 15.37%              | 14.44%               |            656   |            516   |              140   |          3053.7 |          2564.3 |             489.3 |
| student_exam_plan            | education_chat    | 16.36%               | 6.61%               | 4.39%                |            566   |            472.7 |               93.3 |          2469.7 |          2290.3 |             179.3 |
| workplace_conflict           | advice_chat       | 14.94%               | 9.34%               | 7.70%                |            709.3 |            602.7 |              106.7 |          2905.7 |          2630   |             275.7 |
| product_feedback_summary     | product_chat      | 13.90%               | 14.04%              | 13.36%               |            762.7 |            656   |              106.7 |          3121   |          2684.3 |             436.7 |
| remote_team_retrospective    | work_chat         | 13.86%               | 11.43%              | 10.49%               |            572.7 |            492.7 |               80   |          2927   |          2591.7 |             335.3 |
| language_learning_restart    | education_chat    | 13.21%               | 9.38%               | 8.15%                |            576   |            499.3 |               76.7 |          2638.7 |          2392   |             246.7 |
| neighborhood_volunteer_event | community_chat    | 12.91%               | 8.71%               | 7.60%                |            589.3 |            512.7 |               76.7 |          2805.3 |          2559   |             246.3 |
| teen_phone_boundaries        | family_chat       | 12.42%               | 3.72%               | 1.20%                |            559.3 |            489.3 |               70   |          2539.3 |          2445   |              94.3 |
| moving_with_pet              | life_chat         | 11.45%               | 5.79%               | 4.20%                |            636   |            562.7 |               73.3 |          2983   |          2809   |             174   |
| wedding_budget_talk          | relationship_chat | 11.10%               | 9.81%               | 9.88%                |            596   |            529.3 |               66.7 |          2883.3 |          2590   |             293.3 |
| meal_prep_for_parents        | family_chat       | 10.92%               | -7.05%              | -11.16%              |            606   |            539.3 |               66.7 |          2876.7 |          3063.3 |            -186.7 |
| daily_health_routine         | daily_chat        | 10.82%               | 6.68%               | 5.07%                |           1412.7 |           1259.3 |              153.3 |          3744.7 |          3464.7 |             280   |
| family_trip_planning         | travel_chat       | 9.58%                | -0.94%              | -4.90%               |            796   |            719.3 |               76.7 |          3312   |          3351.7 |             -39.7 |
| personal_finance_reset       | finance_chat      | 7.48%                | 10.34%              | 11.52%               |            619.3 |            572.7 |               46.7 |          2696.7 |          2407.7 |             289   |
| housing_decision             | decision_chat     | 6.56%                | 14.45%              | 17.20%               |            809.3 |            756   |               53.3 |          3119.3 |          2669   |             450.3 |
| solo_founder_weekly_plan     | startup_chat      | 6.31%                | 11.47%              | 13.03%               |            629.3 |            589.3 |               40   |          3060.7 |          2704.7 |             356   |
| career_change_reflection     | career_chat       | 4.21%                | 2.80%               | 2.05%                |            629.3 |            602.7 |               26.7 |          2825.3 |          2752   |              73.3 |
| home_office_setup            | life_chat         | 3.91%                | 2.91%               | 2.50%                |            592.7 |            569.3 |               23.3 |          2763.7 |          2684.7 |              79   |
| book_club_launch             | community_chat    | 1.74%                | -1.71%              | -1.98%               |            569.3 |            559.3 |               10   |          2756.3 |          2790   |             -33.7 |

## Appendix B. 페어별 상세표

| case_id                      | category          |   repeat |   KO Prompt |   EN Prompt |   Prompt 차이 | Prompt 절감률   |   KO Total |   EN Total |   Total 차이 | Total 절감률   |
|:-----------------------------|:------------------|---------:|------------:|------------:|--------------:|:----------------|-----------:|-----------:|-------------:|:---------------|
| book_club_launch             | community_chat    |        1 |         175 |         172 |             3 | 1.71%           |       2349 |       2512 |         -163 | -6.94%         |
| book_club_launch             | community_chat    |        3 |         516 |         507 |             9 | 1.74%           |       2754 |       2788 |          -34 | -1.23%         |
| book_club_launch             | community_chat    |        6 |        1017 |         999 |            18 | 1.77%           |       3166 |       3070 |           96 | 3.03%          |
| career_change_reflection     | career_chat       |        1 |         193 |         185 |             8 | 4.15%           |       2530 |       2428 |          102 | 4.03%          |
| career_change_reflection     | career_chat       |        3 |         570 |         546 |            24 | 4.21%           |       2707 |       2588 |          119 | 4.40%          |
| career_change_reflection     | career_chat       |        6 |        1125 |        1077 |            48 | 4.27%           |       3239 |       3240 |           -1 | -0.03%         |
| daily_health_routine         | daily_chat        |        1 |         428 |         382 |            46 | 10.75%          |       2887 |       2711 |          176 | 6.10%          |
| daily_health_routine         | daily_chat        |        3 |        1275 |        1137 |           138 | 10.82%          |       3402 |       3344 |           58 | 1.70%          |
| daily_health_routine         | daily_chat        |        6 |        2535 |        2259 |           276 | 10.89%          |       4945 |       4339 |          606 | 12.25%         |
| family_trip_planning         | travel_chat       |        1 |         243 |         220 |            23 | 9.47%           |       3009 |       2951 |           58 | 1.93%          |
| family_trip_planning         | travel_chat       |        3 |         720 |         651 |            69 | 9.58%           |       3081 |       3103 |          -22 | -0.71%         |
| family_trip_planning         | travel_chat       |        6 |        1425 |        1287 |           138 | 9.68%           |       3846 |       4001 |         -155 | -4.03%         |
| home_office_setup            | life_chat         |        1 |         182 |         175 |             7 | 3.85%           |       2337 |       2300 |           37 | 1.58%          |
| home_office_setup            | life_chat         |        3 |         537 |         516 |            21 | 3.91%           |       2764 |       2581 |          183 | 6.62%          |
| home_office_setup            | life_chat         |        6 |        1059 |        1017 |            42 | 3.97%           |       3190 |       3173 |           17 | 0.53%          |
| housing_decision             | decision_chat     |        1 |         247 |         231 |            16 | 6.48%           |       2666 |       2270 |          396 | 14.85%         |
| housing_decision             | decision_chat     |        3 |         732 |         684 |            48 | 6.56%           |       2933 |       2520 |          413 | 14.08%         |
| housing_decision             | decision_chat     |        6 |        1449 |        1353 |            96 | 6.63%           |       3759 |       3217 |          542 | 14.42%         |
| language_learning_restart    | education_chat    |        1 |         177 |         154 |            23 | 12.99%          |       2238 |       2073 |          165 | 7.37%          |
| language_learning_restart    | education_chat    |        3 |         522 |         453 |            69 | 13.22%          |       2635 |       2265 |          370 | 14.04%         |
| language_learning_restart    | education_chat    |        6 |        1029 |         891 |           138 | 13.41%          |       3043 |       2838 |          205 | 6.74%          |
| meal_prep_for_parents        | family_chat       |        1 |         186 |         166 |            20 | 10.75%          |       2418 |       2697 |         -279 | -11.54%        |
| meal_prep_for_parents        | family_chat       |        3 |         549 |         489 |            60 | 10.93%          |       2862 |       3103 |         -241 | -8.42%         |
| meal_prep_for_parents        | family_chat       |        6 |        1083 |         963 |           120 | 11.08%          |       3350 |       3390 |          -40 | -1.19%         |
| moving_with_pet              | life_chat         |        1 |         195 |         173 |            22 | 11.28%          |       2525 |       2439 |           86 | 3.41%          |
| moving_with_pet              | life_chat         |        3 |         576 |         510 |            66 | 11.46%          |       2996 |       2702 |          294 | 9.81%          |
| moving_with_pet              | life_chat         |        6 |        1137 |        1005 |           132 | 11.61%          |       3428 |       3286 |          142 | 4.14%          |
| neighborhood_volunteer_event | community_chat    |        1 |         181 |         158 |            23 | 12.71%          |       2379 |       2218 |          161 | 6.77%          |
| neighborhood_volunteer_event | community_chat    |        3 |         534 |         465 |            69 | 12.92%          |       2822 |       2502 |          320 | 11.34%         |
| neighborhood_volunteer_event | community_chat    |        6 |        1053 |         915 |           138 | 13.11%          |       3215 |       2957 |          258 | 8.02%          |
| new_manager_onboarding       | work_chat         |        1 |         186 |         140 |            46 | 24.73%          |       2388 |       2193 |          195 | 8.17%          |
| new_manager_onboarding       | work_chat         |        3 |         549 |         411 |           138 | 25.14%          |       2769 |       2346 |          423 | 15.28%         |
| new_manager_onboarding       | work_chat         |        6 |        1083 |         807 |           276 | 25.48%          |       3454 |       2872 |          582 | 16.85%         |
| personal_finance_reset       | finance_chat      |        1 |         190 |         176 |            14 | 7.37%           |       2175 |       2012 |          163 | 7.49%          |
| personal_finance_reset       | finance_chat      |        3 |         561 |         519 |            42 | 7.49%           |       2592 |       2317 |          275 | 10.61%         |
| personal_finance_reset       | finance_chat      |        6 |        1107 |        1023 |            84 | 7.59%           |       3323 |       2894 |          429 | 12.91%         |
| product_feedback_summary     | product_chat      |        1 |         233 |         201 |            32 | 13.73%          |       2588 |       2253 |          335 | 12.94%         |
| product_feedback_summary     | product_chat      |        3 |         690 |         594 |            96 | 13.91%          |       3285 |       2589 |          696 | 21.19%         |
| product_feedback_summary     | product_chat      |        6 |        1365 |        1173 |           192 | 14.07%          |       3490 |       3211 |          279 | 7.99%          |
| remote_team_retrospective    | work_chat         |        1 |         176 |         152 |            24 | 13.64%          |       2525 |       2364 |          161 | 6.38%          |
| remote_team_retrospective    | work_chat         |        3 |         519 |         447 |            72 | 13.87%          |       2976 |       2286 |          690 | 23.19%         |
| remote_team_retrospective    | work_chat         |        6 |        1023 |         879 |           144 | 14.08%          |       3280 |       3125 |          155 | 4.73%          |
| small_cafe_marketing         | business_chat     |        1 |         201 |         159 |            42 | 20.90%          |       2484 |       2242 |          242 | 9.74%          |
| small_cafe_marketing         | business_chat     |        3 |         594 |         468 |           126 | 21.21%          |       3060 |       2568 |          492 | 16.08%         |
| small_cafe_marketing         | business_chat     |        6 |        1173 |         921 |           252 | 21.48%          |       3617 |       2883 |          734 | 20.29%         |
| solo_founder_weekly_plan     | startup_chat      |        1 |         193 |         181 |            12 | 6.22%           |       2657 |       2464 |          193 | 7.26%          |
| solo_founder_weekly_plan     | startup_chat      |        3 |         570 |         534 |            36 | 6.32%           |       2996 |       2529 |          467 | 15.59%         |
| solo_founder_weekly_plan     | startup_chat      |        6 |        1125 |        1053 |            72 | 6.40%           |       3529 |       3121 |          408 | 11.56%         |
| student_exam_plan            | education_chat    |        1 |         174 |         146 |            28 | 16.09%          |       2096 |       2039 |           57 | 2.72%          |
| student_exam_plan            | education_chat    |        3 |         513 |         429 |            84 | 16.37%          |       2316 |       2207 |          109 | 4.71%          |
| student_exam_plan            | education_chat    |        6 |        1011 |         843 |           168 | 16.62%          |       2997 |       2625 |          372 | 12.41%         |
| teen_phone_boundaries        | family_chat       |        1 |         172 |         151 |            21 | 12.21%          |       2204 |       2095 |          109 | 4.95%          |
| teen_phone_boundaries        | family_chat       |        3 |         507 |         444 |            63 | 12.43%          |       2502 |       2462 |           40 | 1.60%          |
| teen_phone_boundaries        | family_chat       |        6 |         999 |         873 |           126 | 12.61%          |       2912 |       2778 |          134 | 4.60%          |
| wedding_budget_talk          | relationship_chat |        1 |         183 |         163 |            20 | 10.93%          |       2447 |       2346 |          101 | 4.13%          |
| wedding_budget_talk          | relationship_chat |        3 |         540 |         480 |            60 | 11.11%          |       2842 |       2448 |          394 | 13.86%         |
| wedding_budget_talk          | relationship_chat |        6 |        1065 |         945 |           120 | 11.27%          |       3361 |       2976 |          385 | 11.45%         |
| workplace_conflict           | advice_chat       |        1 |         217 |         185 |            32 | 14.75%          |       2460 |       2278 |          182 | 7.40%          |
| workplace_conflict           | advice_chat       |        3 |         642 |         546 |            96 | 14.95%          |       2818 |       2527 |          291 | 10.33%         |
| workplace_conflict           | advice_chat       |        6 |        1269 |        1077 |           192 | 15.13%          |       3439 |       3085 |          354 | 10.29%         |

## Appendix C. 참고 지표: 지연시간

데이터에 포함된 `latency_ms` 기준으로 영어 호출의 평균 지연시간 절감률은 **6.64%**, 중앙값은 **6.23%**였습니다. 다만 지연시간은 실행 환경, 큐 상태, 생성 길이 등에 영향을 받으므로 토큰 비교의 보조 지표로만 해석해야 합니다.

| case_id                      | category          | 평균 latency 절감률   |
|:-----------------------------|:------------------|:----------------------|
| housing_decision             | decision_chat     | 16.83%                |
| small_cafe_marketing         | business_chat     | 15.46%                |
| product_feedback_summary     | product_chat      | 14.35%                |
| solo_founder_weekly_plan     | startup_chat      | 12.78%                |
| new_manager_onboarding       | work_chat         | 11.27%                |
| personal_finance_reset       | finance_chat      | 11.22%                |
| remote_team_retrospective    | work_chat         | 10.84%                |
| wedding_budget_talk          | relationship_chat | 9.04%                 |
| family_trip_planning         | travel_chat       | 8.86%                 |
| language_learning_restart    | education_chat    | 8.78%                 |
| neighborhood_volunteer_event | community_chat    | 8.59%                 |
| workplace_conflict           | advice_chat       | 6.64%                 |
| student_exam_plan            | education_chat    | 4.97%                 |
| moving_with_pet              | life_chat         | 4.72%                 |
| home_office_setup            | life_chat         | 2.98%                 |
| career_change_reflection     | career_chat       | 2.03%                 |
| teen_phone_boundaries        | family_chat       | 1.62%                 |
| book_club_launch             | community_chat    | -1.91%                |
| daily_health_routine         | daily_chat        | -7.69%                |
| meal_prep_for_parents        | family_chat       | -8.50%                |

---

### Markdown 패키지 내 차트 파일

패키지 ZIP을 사용할 경우 아래 이미지가 `assets/` 폴더에 포함됩니다.

- `assets/chart_prompt_reduction_by_case.png`
- `assets/chart_total_reduction_by_case.png`
- `assets/chart_reduction_by_repeat.png`
- `assets/chart_prompt_total_scatter.png`
