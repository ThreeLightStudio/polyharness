# Korean/English Token Benchmark Report

[한국어](korean_english_token_benchmark_report.ko.md)

Generated: `2026-06-08T23:20:29`

This report summarizes the recorded Ollama benchmark comparing equivalent Korean and English prompts. It is a public-facing English companion to the original Korean report.

## Dataset

- Prompt pairs: `20`
- Repeat levels: `1`, `3`, `6`
- Raw Ollama calls: `120`
- Korean/English paired comparisons: `60`
- Model: `gemma4:26b-a4b-it-q4_K_M`

The dataset uses synthetic Korean/English prompt pairs across daily chat, travel, work, education, business, finance, family, community, career, and lifestyle scenarios.

## Aggregate Result

- Korean prompt tokens total: `40,480`
- English prompt tokens total: `35,860`
- Prompt-token delta: `4,620`
- Average prompt-token reduction: `11.4%`
- Median prompt-token reduction: `11.27%`
- Average total-token reduction: `7.33%`

Prompt-token reduction appeared in all `60/60` paired comparisons. Total-token reduction appeared in `52/60` paired comparisons, while `8/60` comparisons used more total tokens in English because generated output length varied.

## Strongest Prompt-Token Reduction Cases

| case_id | category | average prompt reduction | average total reduction |
| --- | --- | ---: | ---: |
| `new_manager_onboarding` | `work_chat` | `25.12%` | `13.43%` |
| `small_cafe_marketing` | `business_chat` | `21.20%` | `15.37%` |
| `student_exam_plan` | `education_chat` | `16.36%` | `6.61%` |
| `workplace_conflict` | `advice_chat` | `14.94%` | `9.34%` |
| `product_feedback_summary` | `product_chat` | `13.90%` | `14.04%` |

## Weakest Prompt-Token Reduction Cases

| case_id | category | average prompt reduction | average total reduction |
| --- | --- | ---: | ---: |
| `book_club_launch` | `community_chat` | `1.74%` | `-1.71%` |
| `home_office_setup` | `life_chat` | `3.91%` | `2.91%` |
| `career_change_reflection` | `career_chat` | `4.21%` | `2.80%` |
| `solo_founder_weekly_plan` | `startup_chat` | `6.31%` | `11.47%` |
| `housing_decision` | `decision_chat` | `6.56%` | `14.45%` |

## Interpretation

The benchmark supports a narrow claim: for this model and dataset, equivalent English prompts used fewer main-LLM prompt tokens than Korean prompts. It does not prove broad total-token savings, cost savings, or performance improvements across other models or datasets.

Use this positioning:

```text
PolyHarness reduces main-LLM input-token load for Korean-heavy chat contexts by normalizing Korean prompts into English before the main model call.
```

Avoid this positioning:

```text
PolyHarness dramatically reduces total LLM token usage for every chat request.
```

## Source Files

- `../latest/raw-results.jsonl`
- `../latest/paired-results.csv`
- `../latest/summary.md`
- `korean_english_token_benchmark_report.ko.md`

Chart images are stored in `assets/`.
