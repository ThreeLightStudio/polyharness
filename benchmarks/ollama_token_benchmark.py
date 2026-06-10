#!/usr/bin/env python3
import argparse
import asyncio
import csv
import json
import statistics
import time
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

import httpx


DATASET_PAIRS = [
    {
        "id": "daily_health_routine",
        "category": "daily_chat",
        "ko": """나는 이번 달부터 친구 두 명과 매주 한 번씩 만나서 서로의 생활 리듬을 정리하고, 운동과 식습관을 조금씩 개선하려고 해. 세 명 모두 직장인이고 평일에는 퇴근 시간이 들쭉날쭉해서 너무 빡빡한 계획은 오래 유지하기 어렵다. 한 명은 야근이 잦고, 한 명은 아침형 인간이고, 나는 밤에 집중이 잘 되는 편이야. 우리는 건강을 챙기고 싶지만 완벽한 다이어트나 무리한 운동 계획보다는, 실제로 지킬 수 있는 루틴을 만들고 싶다.

상황을 조금 더 자세히 설명하면 이래. 우리 셋은 서울에 살고 있지만 사는 동네가 서로 달라서 평일에는 온라인으로 체크인하고, 주말에는 가능하면 오프라인으로 한 번 만나려고 한다. 예산은 한 사람당 한 달에 8만 원 정도까지는 괜찮고, 헬스장 등록이나 비싼 클래스보다는 산책, 집에서 할 수 있는 운동, 간단한 식단 준비, 저렴한 동네 카페 모임 같은 방식이 더 좋다. 식사는 한국식 집밥을 기본으로 하고 싶고, 닭가슴살만 먹는 식단처럼 금방 질리는 방식은 피하고 싶다. 배달 음식은 완전히 끊기보다는 주 1회 정도로 제한하는 정도가 현실적일 것 같다.

우리가 원하는 건 단순한 운동표가 아니라, 서로 부담을 주지 않으면서도 계속 이어갈 수 있는 4주짜리 생활 개선 프로그램이야. 매주 목표가 조금씩 달라졌으면 좋겠고, 체크인 질문도 포함되면 좋겠다. 예를 들어 첫 주는 현재 생활을 관찰하고, 둘째 주는 수면과 산책을 정리하고, 셋째 주는 식사 준비를 가볍게 시작하고, 넷째 주는 유지 가능한 규칙으로 정리하는 식이면 좋겠다.""",
        "en": """Starting this month, I want to meet once a week with two friends so that we can review our daily routines together and gradually improve our exercise habits and eating patterns. All three of us are office workers, and our weekday finishing times are inconsistent, so a plan that is too strict will probably be hard to maintain. One friend often works late, one friend is a morning person, and I tend to focus better at night. We want to take better care of our health, but instead of a perfect diet or an intense workout plan, we want to build a routine that we can realistically keep.

Here is a little more context. The three of us all live in Seoul, but in different neighborhoods, so on weekdays we want to check in online, and on weekends we would like to meet in person once if possible. A budget of around 80,000 KRW per person per month is fine, but we would prefer walks, exercises we can do at home, simple meal preparation, and inexpensive neighborhood cafe meetings rather than gym memberships or expensive classes. For meals, we want to keep Korean-style home cooking as the base, and we want to avoid plans that quickly become boring, such as eating only chicken breast. Instead of completely cutting out delivery food, limiting it to about once a week feels more realistic.

What we want is not just an exercise chart, but a four-week lifestyle improvement program that we can continue without putting too much pressure on each other. It would be nice if the goal changed slightly each week, and if the plan included check-in questions. For example, the first week could be about observing our current lifestyles, the second week could focus on sleep and walking, the third week could gently introduce meal preparation, and the fourth week could turn everything into sustainable rules.""",
    },
    {
        "id": "family_trip_planning",
        "category": "travel_chat",
        "ko": """부모님과 초등학생 조카 한 명을 데리고 부산으로 2박 3일 여행을 가려고 한다. 부모님은 오래 걷는 일정을 힘들어하시고, 조카는 체험 활동이 없으면 금방 지루해한다. 우리는 바다를 보고 싶지만 너무 유명한 관광지만 도는 여행은 피하고 싶다. 숙소는 해운대나 광안리처럼 이동이 편한 곳이면 좋겠고, 식사는 해산물을 중심으로 하되 아이가 먹을 수 있는 메뉴도 함께 고려해야 한다.

여행 일정은 무리하지 않게 오전, 오후, 저녁으로 나눠서 제안해줘. 이동 시간은 너무 길지 않았으면 좋겠고, 비가 오는 경우를 대비한 대체 일정도 포함해줘. 부모님이 쉴 수 있는 카페나 실내 공간, 조카가 좋아할 만한 체험형 활동, 가족 사진을 찍기 좋은 장소도 넣어줘. 전체 예산은 숙소 제외 1인당 25만 원 정도로 생각하고 있다.""",
        "en": """I am planning a two-night, three-day trip to Busan with my parents and one elementary-school-aged niece or nephew. My parents find long walking schedules difficult, and the child gets bored quickly if there are no hands-on activities. We want to see the ocean, but we do not want a trip that only visits the most famous tourist spots. It would be nice if the accommodation were somewhere convenient for transportation, such as Haeundae or Gwangalli, and meals should focus on seafood while also considering dishes that a child can eat.

Please suggest an itinerary divided into morning, afternoon, and evening without making it too exhausting. I would prefer travel times not to be too long, and I would like backup plans in case it rains. Include cafes or indoor spaces where my parents can rest, hands-on activities that a child might enjoy, and places that are good for taking family photos. The budget is around 250,000 KRW per person excluding accommodation.""",
    },
    {
        "id": "workplace_conflict",
        "category": "advice_chat",
        "ko": """회사에서 같이 일하는 동료와 소통 방식이 잘 맞지 않아 고민이다. 나는 중요한 내용을 문서로 정리해서 공유하는 편인데, 그 동료는 회의 중에 바로 결정하고 빠르게 움직이는 방식을 선호한다. 그래서 나는 결정 근거가 부족하다고 느끼고, 동료는 내가 너무 느리고 방어적이라고 느끼는 것 같다. 프로젝트 일정은 빠듯하고, 둘 다 나쁜 의도가 있는 것은 아니지만 서로 점점 예민해지고 있다.

다음 주에 이 동료와 30분 정도 따로 이야기할 기회가 있다. 감정적으로 비난하는 느낌은 피하면서도, 앞으로의 협업 방식을 구체적으로 조정하고 싶다. 내가 먼저 어떤 식으로 말을 꺼내면 좋을지, 상대가 방어적으로 반응할 때 어떻게 받아야 할지, 회의 후에 합의 내용을 어떻게 문서화하면 좋을지 알려줘. 실제로 사용할 수 있는 대화 예시도 포함해줘.""",
        "en": """I am worried because my communication style does not match well with a colleague at work. I tend to organize important information in writing and share it as documentation, while this colleague prefers making decisions during meetings and moving quickly. As a result, I feel that decisions often lack enough reasoning, while the colleague seems to feel that I am too slow and defensive. The project schedule is tight, and neither of us has bad intentions, but we are both becoming increasingly sensitive.

Next week I will have about thirty minutes to talk with this colleague privately. I want to avoid sounding emotionally accusatory, but I also want to adjust our collaboration style in a concrete way. Please explain how I should start the conversation, how to respond if the other person becomes defensive, and how to document our agreement after the meeting. Include examples of wording I could actually use.""",
    },
    {
        "id": "product_feedback_summary",
        "category": "product_chat",
        "ko": """우리가 운영하는 모바일 앱에서 최근 사용자 피드백이 많이 들어왔다. 사용자들은 기능이 많아진 것은 좋지만 홈 화면이 복잡해졌고, 원하는 기능을 찾기 어렵다고 말한다. 특히 신규 사용자는 첫 실행 후 무엇을 해야 하는지 모르겠다는 반응이 많고, 기존 사용자는 자주 쓰던 기능이 메뉴 깊숙한 곳으로 들어가서 불편하다고 한다. 반면 일부 파워 유저는 더 많은 설정 옵션과 자동화 기능을 원한다.

이 피드백을 바탕으로 제품팀 회의에서 논의할 수 있는 형태로 정리해줘. 사용자군을 신규 사용자, 일반 사용자, 파워 유저로 나누고, 각 사용자군의 핵심 불만과 기대를 표로 정리해줘. 그 다음 우선순위가 높은 개선안 5개를 제안하고, 각 개선안의 장점, 리스크, 실험 방법을 함께 설명해줘. 너무 추상적인 전략 말고 실제 다음 스프린트에서 검토할 수 있는 수준이면 좋겠다.""",
        "en": """Our mobile app has recently received a lot of user feedback. Users say that it is good that the app has more features, but the home screen has become complicated and it is hard to find the features they want. New users especially say that after opening the app for the first time, they do not know what to do next, while existing users say that features they used frequently have moved deep into menus and become inconvenient. On the other hand, some power users want more settings and automation features.

Please organize this feedback in a form that the product team can discuss in a meeting. Divide the users into new users, general users, and power users, and summarize each group's main complaints and expectations in a table. Then suggest five high-priority improvements, and explain the benefits, risks, and experiment method for each one. I would prefer concrete ideas that can be reviewed in the next sprint rather than abstract strategy.""",
    },
    {
        "id": "housing_decision",
        "category": "decision_chat",
        "ko": """지금 살고 있는 집의 전세 계약이 6개월 뒤에 끝나서 이사를 고민하고 있다. 현재 집은 회사와 가깝고 주변 생활 인프라가 좋아서 편하지만, 월 관리비가 높고 집이 오래되어 겨울에 춥다. 새로 알아본 집은 조금 더 저렴하고 신축에 가깝지만 회사까지 통근 시간이 25분 정도 늘어난다. 나는 재택근무를 주 2회 정도 하고, 배우자는 거의 매일 출근한다. 둘 다 저축을 늘리고 싶지만 삶의 질도 너무 낮추고 싶지는 않다.

현재 집에 계속 사는 경우와 새 집으로 이사하는 경우를 비교해서 의사결정 프레임워크를 만들어줘. 비용, 통근 시간, 생활 편의, 건강과 피로도, 장기 저축 목표를 기준으로 비교하고 싶다. 단순히 어느 쪽이 낫다고 말하기보다는, 우리가 어떤 질문에 답하면 결정을 내릴 수 있을지 알려줘. 마지막에는 대화하면서 사용할 수 있는 체크리스트를 만들어줘.""",
        "en": """The jeonse contract for my current home ends in six months, so I am thinking about whether to move. The current home is convenient because it is close to work and has good neighborhood infrastructure, but the monthly maintenance fee is high and the building is old, so it gets cold in winter. The new place I found is a little cheaper and closer to being newly built, but the commute to work would increase by about twenty-five minutes. I work from home about two days a week, while my spouse goes to the office almost every day. We both want to save more money, but we do not want to lower our quality of life too much.

Please create a decision-making framework comparing staying in the current home with moving to the new place. I want to compare cost, commute time, daily convenience, health and fatigue, and long-term savings goals. Instead of simply saying which option is better, tell us what questions we should answer in order to make the decision. At the end, create a checklist we can use while discussing it together.""",
    },
    {
        "id": "meal_prep_for_parents",
        "category": "family_chat",
        "ko": """부모님이 최근 건강검진에서 혈압과 혈당을 조심하라는 이야기를 들었다. 두 분 모두 한식을 좋아하시고, 갑자기 식단을 완전히 바꾸면 오래 유지하지 못하실 것 같다. 짜게 먹는 습관이 있고 국이나 찌개를 자주 드시지만, 밥상에서 즐거움이 사라지는 방식은 원하지 않는다.

일주일 단위로 현실적인 식사 개선 계획을 만들어줘. 아침, 점심, 저녁을 모두 완벽하게 통제하기보다는, 가장 효과가 큰 습관부터 바꾸는 방식이면 좋겠다. 장보기 목록, 국물 요리의 나트륨을 줄이는 방법, 외식할 때 선택 기준, 부모님께 잔소리처럼 들리지 않게 말하는 방법까지 포함해줘.""",
        "en": """My parents recently had a health checkup and were told to be careful about blood pressure and blood sugar. Both of them like Korean food, and if they suddenly change their diet completely, they probably will not be able to keep it up. They are used to eating salty food and often eat soups or stews, but I do not want meals to lose their sense of enjoyment.

Please create a realistic weekly meal improvement plan. Instead of trying to perfectly control breakfast, lunch, and dinner, focus on changing the habits that will have the biggest effect first. Include a grocery list, ways to reduce sodium in soup-based dishes, criteria for choosing food when eating out, and ways to talk to my parents without sounding like I am nagging them.""",
    },
    {
        "id": "new_manager_onboarding",
        "category": "work_chat",
        "ko": """다음 달부터 작은 팀의 매니저 역할을 맡게 되었다. 팀원은 네 명이고, 모두 실력은 있지만 서로 일하는 방식이 다르다. 한 명은 빠르게 실행하는 것을 좋아하고, 한 명은 꼼꼼한 문서화를 중요하게 여기며, 한 명은 회의가 많아지는 것을 싫어하고, 한 명은 피드백을 받을 때 쉽게 위축된다.

처음 30일 동안 내가 어떤 방식으로 팀을 파악하고 신뢰를 쌓으면 좋을지 계획을 만들어줘. 1:1 미팅 질문, 팀 운영 원칙, 회의 리듬, 문서화 방식, 피드백을 안전하게 주고받는 방법을 포함해줘. 권위적으로 보이지 않으면서도 방향성을 분명히 잡는 톤이면 좋겠다.""",
        "en": """Starting next month, I will become the manager of a small team. There are four team members, and they are all capable, but they have different working styles. One person likes moving quickly, one values careful documentation, one dislikes having too many meetings, and one tends to become discouraged when receiving feedback.

Please create a plan for how I should understand the team and build trust during the first thirty days. Include questions for one-on-one meetings, team operating principles, meeting rhythm, documentation style, and ways to give and receive feedback safely. I want the tone to be clear about direction without feeling authoritarian.""",
    },
    {
        "id": "student_exam_plan",
        "category": "education_chat",
        "ko": """고등학생 동생이 중간고사를 준비하고 있는데 계획을 세우는 데 어려움을 겪고 있다. 시험까지 3주가 남았고, 국어와 영어는 어느 정도 자신 있지만 수학과 과학은 개념이 많이 흔들린다. 동생은 계획을 너무 촘촘하게 세우면 금방 포기하고, 스마트폰 사용 때문에 집중 시간이 자주 깨진다.

3주짜리 시험 준비 계획을 만들어줘. 과목별 우선순위, 하루 공부 시간 배분, 오답노트 방식, 스마트폰 사용을 줄이는 현실적인 방법, 시험 직전 3일 동안의 마무리 전략을 포함해줘. 동생에게 바로 보여줄 수 있게 부담스럽지 않은 말투로 작성해줘.""",
        "en": """My younger sibling in high school is preparing for midterms and is having trouble making a study plan. There are three weeks left until the exams. Korean and English feel somewhat manageable, but math and science concepts are shaky. If the plan is too packed, my sibling gives up quickly, and smartphone use often breaks concentration.

Please create a three-week exam preparation plan. Include subject priorities, daily study time allocation, a method for reviewing wrong answers, realistic ways to reduce smartphone use, and a final strategy for the last three days before the exams. Write it in a tone that I can show directly to my sibling without making it feel overwhelming.""",
    },
    {
        "id": "small_cafe_marketing",
        "category": "business_chat",
        "ko": """동네에서 작은 카페를 운영하는 지인이 있다. 커피 맛은 괜찮고 단골도 조금 있지만, 근처에 대형 프랜차이즈가 생긴 뒤로 신규 손님이 줄었다. 예산이 많지 않아서 큰 광고는 어렵고, 인스타그램도 가끔 올리지만 꾸준히 운영하지 못하고 있다. 카페의 장점은 조용한 분위기, 직접 만든 디저트, 사장님의 친절한 응대다.

한 달 동안 실행할 수 있는 저예산 마케팅 계획을 만들어줘. 인스타그램 콘텐츠 아이디어, 동네 손님을 붙잡는 방법, 작은 이벤트, 리뷰를 자연스럽게 유도하는 방법, 매장 안에서 바꿀 수 있는 작은 요소를 포함해줘. 너무 화려한 브랜딩 말고 실제로 사장님 혼자 할 수 있는 수준이면 좋겠다.""",
        "en": """An acquaintance runs a small neighborhood cafe. The coffee tastes good and there are some regular customers, but new customers have decreased since a large franchise opened nearby. There is not much budget, so big advertising is difficult. They post on Instagram occasionally but have not been able to manage it consistently. The cafe's strengths are a quiet atmosphere, handmade desserts, and the owner's friendly service.

Please create a low-budget marketing plan that can be executed over one month. Include Instagram content ideas, ways to retain neighborhood customers, small events, natural ways to encourage reviews, and small changes that can be made inside the store. I would prefer something realistic that the owner can do alone rather than flashy branding.""",
    },
    {
        "id": "personal_finance_reset",
        "category": "finance_chat",
        "ko": """최근 몇 달 동안 스트레스 때문에 배달 음식과 충동구매가 늘어서 카드값이 부담스러워졌다. 월급은 고정되어 있고 큰 빚은 없지만, 저축이 거의 되지 않는 상태다. 가계부를 여러 번 시도했지만 너무 귀찮아서 오래 가지 못했다. 완벽하게 절약하기보다는 돈이 새는 구멍을 파악하고 다시 안정감을 찾고 싶다.

다음 6주 동안 실천할 수 있는 개인 재정 리셋 계획을 만들어줘. 지출을 분류하는 간단한 방식, 배달 음식과 충동구매를 줄이는 방법, 자동이체와 비상금 설정, 주간 점검 질문, 실패했을 때 다시 시작하는 방법을 포함해줘. 죄책감을 주는 말투가 아니라 현실적인 코치처럼 말해줘.""",
        "en": """Over the past few months, stress has led me to order more delivery food and make more impulse purchases, so my credit card bill has become burdensome. My salary is fixed and I do not have major debt, but I am barely saving anything. I have tried keeping a household account book several times, but it felt too annoying and did not last. Rather than saving perfectly, I want to identify where money is leaking and regain a sense of stability.

Please create a personal finance reset plan that I can practice over the next six weeks. Include a simple way to categorize spending, ways to reduce delivery food and impulse purchases, automatic transfers and emergency fund setup, weekly check-in questions, and how to restart after failing. Please speak like a realistic coach rather than using a guilt-inducing tone.""",
    },
    {
        "id": "remote_team_retrospective",
        "category": "work_chat",
        "ko": """우리 팀은 전원 원격으로 일하고 있고 최근 프로젝트가 끝났다. 일정은 맞췄지만 중간에 커뮤니케이션이 자주 꼬였고, 같은 내용을 여러 채널에서 반복해서 설명하는 일이 많았다. 회고를 하려고 하지만 팀원들이 회고를 형식적인 절차로 느끼는 것 같아 걱정이다.

1시간짜리 원격 회고 진행안을 만들어줘. 사전에 보내야 할 안내문, 회고에서 사용할 질문, 말이 적은 팀원도 참여하게 만드는 방법, 액션 아이템을 너무 많이 만들지 않는 방법, 회고 후 정리 문서 구조를 포함해줘. 분위기는 솔직하지만 누군가를 탓하는 느낌이 들지 않게 설계해줘.""",
        "en": """Our team works fully remotely, and we recently finished a project. We met the schedule, but communication often got tangled along the way, and we had to explain the same things repeatedly across multiple channels. We want to run a retrospective, but I am worried that team members see retrospectives as a formal procedure that does not change much.

Please create a one-hour remote retrospective agenda. Include a message to send in advance, questions to use during the retrospective, ways to help quieter team members participate, ways to avoid creating too many action items, and a structure for the follow-up document. Design the atmosphere to be honest without making it feel like anyone is being blamed.""",
    },
    {
        "id": "moving_with_pet",
        "category": "life_chat",
        "ko": """반려묘와 함께 이사를 준비하고 있다. 고양이는 낯선 환경에 예민하고 이동장에 들어가는 것도 싫어한다. 새 집은 지금 집보다 넓지만, 이사 당일에는 소음과 낯선 사람들이 많을 것 같아서 걱정된다. 나는 이사 준비로 바빠서 고양이 적응까지 세심하게 챙기지 못할까 봐 불안하다.

이사 2주 전부터 이사 후 2주까지의 적응 계획을 만들어줘. 이동장 적응, 짐 싸는 순서, 이사 당일 고양이를 안전하게 두는 방법, 새 집에서 처음 열어줄 방, 식사와 화장실 위치, 이상 행동을 관찰하는 기준을 포함해줘. 초보 보호자도 따라 할 수 있게 단계별로 정리해줘.""",
        "en": """I am preparing to move with my cat. The cat is sensitive to unfamiliar environments and dislikes going into the carrier. The new home is larger than the current one, but I am worried that moving day will involve a lot of noise and unfamiliar people. I am anxious that because I will be busy preparing for the move, I may not be able to carefully support the cat's adjustment.

Please create an adjustment plan from two weeks before the move to two weeks after the move. Include carrier training, the order of packing, how to keep the cat safe on moving day, which room to open first in the new home, where to place food and the litter box, and criteria for observing unusual behavior. Organize it step by step so that even a beginner guardian can follow it.""",
    },
    {
        "id": "book_club_launch",
        "category": "community_chat",
        "ko": """친구들과 작은 독서 모임을 시작하려고 한다. 모두 책을 좋아하지만 읽는 속도와 관심 분야가 다르고, 예전에 모임을 만들었다가 몇 번 만난 뒤 흐지부지된 경험이 있다. 이번에는 부담 없이 오래 이어지는 모임을 만들고 싶다. 매달 한 권을 읽되, 책을 다 못 읽은 사람도 참여할 수 있으면 좋겠다.

첫 3개월 운영 계획을 만들어줘. 책 선정 방식, 모임 시간 구성, 읽지 못한 사람을 배려하는 질문, 온라인 채팅방 운영 규칙, 모임이 흐지부지되지 않게 만드는 작은 장치를 포함해줘. 너무 진지한 세미나가 아니라 친구들이 편하게 참여하는 분위기로 설계해줘.""",
        "en": """I want to start a small book club with friends. Everyone likes books, but our reading speeds and areas of interest are different, and we have had past experiences where a group started and then faded after only a few meetings. This time, I want to create a group that can continue for a long time without feeling burdensome. We would like to read one book per month, but people who could not finish the book should still be able to participate.

Please create an operating plan for the first three months. Include how to choose books, how to structure meeting time, questions that consider people who did not finish reading, rules for the online chat room, and small mechanisms that prevent the group from fading away. Design it as a comfortable gathering for friends rather than a serious seminar.""",
    },
    {
        "id": "solo_founder_weekly_plan",
        "category": "startup_chat",
        "ko": """혼자 작은 SaaS 제품을 만들고 있는 창업자다. 아이디어는 어느 정도 검증했지만 기능 개발, 고객 인터뷰, 랜딩 페이지, 가격 정책, 데모 준비가 모두 밀려 있다. 하루 종일 일해도 진척이 없는 느낌이 들고, 무엇부터 해야 할지 자주 흔들린다. 개발자 출신이라 제품을 계속 고치고 싶지만 실제 고객과 대화하는 일은 미루게 된다.

다음 4주 동안 실행할 수 있는 주간 계획을 만들어줘. 기능 개발과 고객 검증의 균형, 매주 반드시 해야 할 고객 대화, 버리지 말아야 할 핵심 기능과 미뤄도 되는 기능, 간단한 지표 추적, 번아웃을 막는 작업 리듬을 포함해줘. 현실적으로 혼자 실행 가능한 계획이면 좋겠다.""",
        "en": """I am a solo founder building a small SaaS product. The idea has been somewhat validated, but feature development, customer interviews, the landing page, pricing policy, and demo preparation are all behind schedule. Even when I work all day, it feels like I am not making progress, and I often become unsure about what to do first. Because I come from a developer background, I keep wanting to improve the product, but I tend to postpone talking to actual customers.

Please create a weekly plan that I can execute over the next four weeks. Include the balance between feature development and customer validation, customer conversations that must happen every week, core features that should not be dropped and features that can be postponed, simple metric tracking, and a work rhythm that prevents burnout. I want a plan that is realistically executable by one person.""",
    },
    {
        "id": "wedding_budget_talk",
        "category": "relationship_chat",
        "ko": """결혼 준비를 시작했는데 예산 이야기를 할 때마다 서로 예민해진다. 나는 실용적으로 줄일 수 있는 부분은 줄이고 싶고, 상대는 가족과 손님에게 보이는 부분을 너무 소홀히 하고 싶지 않다고 한다. 둘 다 틀린 말은 아니지만 대화가 자꾸 감정적으로 번진다.

예산 대화를 차분하게 하기 위한 대화 구조를 만들어줘. 먼저 확인해야 할 공동 목표, 꼭 쓰고 싶은 항목과 줄여도 되는 항목을 나누는 방법, 부모님 의견이 들어올 때 대응하는 방식, 갈등이 커질 때 잠시 멈추는 문장, 최종 결정을 기록하는 양식을 포함해줘. 서로 편을 가르는 느낌이 아니라 같은 팀이라는 느낌이 들게 해줘.""",
        "en": """We have started preparing for our wedding, and every time we talk about the budget, both of us become sensitive. I want to reduce costs where we can be practical, while my partner does not want to neglect the parts that are visible to family and guests. Neither of us is necessarily wrong, but the conversation keeps becoming emotional.

Please create a conversation structure for discussing the budget calmly. Include shared goals to confirm first, a way to separate items we really want to spend on from items we can reduce, how to respond when parents' opinions enter the conversation, sentences to pause the discussion when conflict escalates, and a template for recording final decisions. Make it feel like we are on the same team rather than taking opposite sides.""",
    },
    {
        "id": "language_learning_restart",
        "category": "education_chat",
        "ko": """영어 공부를 여러 번 시작했다가 중간에 그만둔 경험이 있다. 단어장을 외우거나 문법책을 처음부터 보는 방식은 재미가 없어서 오래 가지 못했다. 하지만 업무에서 영어 이메일을 읽고 간단한 답장을 써야 하는 일이 늘고 있어서 다시 시작해야 한다. 하루에 30분 정도는 낼 수 있지만, 퇴근 후에는 피곤하다.

3개월짜리 영어 학습 재시작 계획을 만들어줘. 업무 이메일 읽기, 짧은 답장 쓰기, 듣기 연습, 단어 정리, 복습 루틴을 포함하되 너무 공부처럼 느껴지지 않게 구성해줘. 매주 성취감을 느낄 수 있는 작은 결과물도 제안해줘.""",
        "en": """I have started studying English several times and quit in the middle each time. Memorizing vocabulary books or reading grammar books from the beginning is not fun for me, so it does not last long. However, at work I increasingly need to read English emails and write simple replies, so I need to start again. I can spend about thirty minutes a day, but I am tired after work.

Please create a three-month plan for restarting English study. Include reading work emails, writing short replies, listening practice, organizing vocabulary, and a review routine, but structure it so that it does not feel too much like studying. Suggest small weekly outputs that can give me a sense of achievement.""",
    },
    {
        "id": "neighborhood_volunteer_event",
        "category": "community_chat",
        "ko": """동네 주민들과 작은 봉사 모임을 만들어 공원 쓰레기 줍기 행사를 열고 싶다. 참여자는 많지 않을 것 같고, 처음에는 6명에서 10명 정도만 모여도 충분하다. 다만 안전 문제, 쓰레기 처리, 참여자 안내, 비가 올 때 대체 계획을 미리 준비해야 한다. 너무 거창한 캠페인처럼 보이면 사람들이 부담스러워할 것 같다.

첫 번째 행사를 준비하는 체크리스트와 운영 계획을 만들어줘. 사전 공지문, 준비물, 당일 역할 분담, 안전 안내, 행사 후 감사 메시지, 다음 모임으로 자연스럽게 이어지는 방법을 포함해줘. 작고 가벼운 동네 모임처럼 느껴지면 좋겠다.""",
        "en": """I want to create a small volunteer group with neighborhood residents and hold a park cleanup event. I do not expect many participants, and at first it would be enough if six to ten people joined. However, we need to prepare in advance for safety issues, trash disposal, participant guidance, and a backup plan in case it rains. If it looks like a grand campaign, people may feel burdened.

Please create a checklist and operating plan for preparing the first event. Include an announcement message, supplies, role assignments on the day, safety guidance, a thank-you message after the event, and a way to naturally lead into the next gathering. I want it to feel like a small and light neighborhood meeting.""",
    },
    {
        "id": "career_change_reflection",
        "category": "career_chat",
        "ko": """현재 직무를 계속할지 다른 분야로 옮길지 고민하고 있다. 지금 일은 안정적이고 팀도 나쁘지 않지만, 성장하고 있다는 느낌이 줄어들었다. 관심 있는 분야는 데이터 분석과 제품 기획인데, 완전히 새로 시작하기에는 나이와 경력 공백이 걱정된다. 당장 퇴사할 생각은 없지만 6개월 안에 방향을 정하고 싶다.

6개월 동안 진로 결정을 준비하는 계획을 만들어줘. 현재 직무에서 확인해야 할 것, 관심 분야를 작게 실험하는 방법, 포트폴리오를 만들 수 있는 사이드 프로젝트, 현직자를 만날 때 물어볼 질문, 이직 또는 내부 이동을 결정하는 기준을 포함해줘. 불안감을 부추기지 않고 차분하게 판단할 수 있게 도와줘.""",
        "en": """I am wondering whether to continue in my current role or move to another field. My current work is stable and the team is not bad, but I feel less and less like I am growing. The fields I am interested in are data analysis and product planning, but I am worried about my age and a possible gap in my career if I start over completely. I do not plan to quit immediately, but I want to decide on a direction within six months.

Please create a six-month plan for preparing this career decision. Include things to check in my current role, ways to experiment with the fields I am interested in on a small scale, side projects that could become portfolio pieces, questions to ask people currently working in those fields, and criteria for deciding whether to change jobs or move internally. Help me judge calmly without increasing my anxiety.""",
    },
    {
        "id": "home_office_setup",
        "category": "life_chat",
        "ko": """재택근무가 늘어나면서 집에서 일하는 공간을 제대로 정리하고 싶다. 지금은 식탁에서 노트북을 쓰고 있는데 허리와 목이 자주 아프고, 일이 끝나도 공간이 분리되지 않아서 계속 일하는 기분이 든다. 방이 크지 않고 예산도 30만 원 정도라 큰 가구를 많이 살 수는 없다.

작은 집에서 재택근무 공간을 개선하는 계획을 만들어줘. 책상과 의자 우선순위, 조명, 케이블 정리, 업무 시작과 종료를 구분하는 의식, 집중을 방해하는 요소를 줄이는 방법, 예산 안에서 구매하면 좋은 물건을 포함해줘. 인테리어보다 실제 몸과 집중력에 도움이 되는 방향이면 좋겠다.""",
        "en": """As remote work has increased, I want to properly organize a workspace at home. Right now I work on my laptop at the dining table, but my back and neck often hurt, and because the space is not separated after work ends, I keep feeling like I am still working. The room is not large, and the budget is around 300,000 KRW, so I cannot buy many large pieces of furniture.

Please create a plan for improving a remote work space in a small home. Include priorities for a desk and chair, lighting, cable organization, rituals that separate the start and end of work, ways to reduce distractions, and items worth buying within the budget. I would prefer a direction that helps my body and concentration rather than focusing only on interior design.""",
    },
    {
        "id": "teen_phone_boundaries",
        "category": "family_chat",
        "ko": """중학생 아이의 스마트폰 사용 시간이 너무 길어져서 가족 안에서 갈등이 생기고 있다. 아이는 친구들과 소통하려면 필요하다고 말하고, 부모는 숙제와 수면이 망가진다고 걱정한다. 강제로 압수하면 반발이 심하고, 그냥 두면 사용 시간이 계속 늘어난다.

가족이 함께 정할 수 있는 스마트폰 사용 규칙을 만들어줘. 아이의 입장을 인정하는 대화 시작법, 평일과 주말의 다른 기준, 숙제와 수면을 보호하는 장치, 규칙을 어겼을 때의 대응, 부모도 함께 지켜야 할 규칙을 포함해줘. 통제보다 합의에 가까운 방식이면 좋겠다.""",
        "en": """A middle school child's smartphone use has become too long, causing conflict within the family. The child says the phone is necessary to communicate with friends, while the parents worry that homework and sleep are being disrupted. If the phone is forcibly taken away, the child strongly resists, but if nothing is done, usage time keeps increasing.

Please create smartphone use rules that the family can decide together. Include how to start the conversation while acknowledging the child's perspective, different standards for weekdays and weekends, safeguards for homework and sleep, how to respond when rules are broken, and rules that parents should also follow. I would prefer an approach based on agreement rather than control.""",
    },
]


@dataclass(frozen=True)
class BenchmarkCase:
    case_id: str
    category: str
    repeat: int
    language: str
    prompt: str


def expand_prompt(text: str, repeat: int) -> str:
    if repeat <= 1:
        return text

    chunks = []
    for index in range(1, repeat + 1):
        chunks.append(f"[Context block {index}]\n{text}")
    return "\n\n".join(chunks)


def build_cases(repeats: list[int]) -> list[BenchmarkCase]:
    cases: list[BenchmarkCase] = []
    for pair in DATASET_PAIRS:
        for repeat in repeats:
            cases.append(
                BenchmarkCase(
                    case_id=pair["id"],
                    category=pair["category"],
                    repeat=repeat,
                    language="ko",
                    prompt=expand_prompt(pair["ko"], repeat),
                )
            )
            cases.append(
                BenchmarkCase(
                    case_id=pair["id"],
                    category=pair["category"],
                    repeat=repeat,
                    language="en",
                    prompt=expand_prompt(pair["en"], repeat),
                )
            )
    return cases


async def call_ollama(
    client: httpx.AsyncClient,
    base_url: str,
    model: str,
    case: BenchmarkCase,
    temperature: float,
) -> dict[str, Any]:
    started = time.perf_counter()
    response = await client.post(
        f"{base_url.rstrip('/')}/api/chat",
        json={
            "model": model,
            "messages": [{"role": "user", "content": case.prompt}],
            "stream": False,
            "options": {"temperature": temperature},
        },
    )
    elapsed_ms = int((time.perf_counter() - started) * 1000)
    response.raise_for_status()
    data = response.json()
    return {
        "case_id": case.case_id,
        "category": case.category,
        "repeat": case.repeat,
        "language": case.language,
        "prompt_chars": len(case.prompt),
        "prompt_eval_count": data.get("prompt_eval_count"),
        "eval_count": data.get("eval_count"),
        "total_tokens": (data.get("prompt_eval_count") or 0) + (data.get("eval_count") or 0),
        "latency_ms": elapsed_ms,
        "model": model,
    }


def pair_rows(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    by_key: dict[tuple[str, int], dict[str, dict[str, Any]]] = {}
    for row in rows:
        key = (row["case_id"], row["repeat"])
        by_key.setdefault(key, {})[row["language"]] = row

    paired = []
    for (case_id, repeat), values in sorted(by_key.items()):
        ko = values.get("ko")
        en = values.get("en")
        if not ko or not en:
            continue
        ko_prompt = ko["prompt_eval_count"] or 0
        en_prompt = en["prompt_eval_count"] or 0
        ko_total = ko["total_tokens"] or 0
        en_total = en["total_tokens"] or 0
        paired.append(
            {
                "case_id": case_id,
                "category": ko["category"],
                "repeat": repeat,
                "ko_prompt_eval_count": ko_prompt,
                "en_prompt_eval_count": en_prompt,
                "prompt_token_delta": ko_prompt - en_prompt,
                "prompt_token_reduction_pct": pct_reduction(ko_prompt, en_prompt),
                "ko_total_tokens": ko_total,
                "en_total_tokens": en_total,
                "total_token_delta": ko_total - en_total,
                "total_token_reduction_pct": pct_reduction(ko_total, en_total),
                "ko_latency_ms": ko["latency_ms"],
                "en_latency_ms": en["latency_ms"],
            }
        )
    return paired


def pct_reduction(before: int, after: int) -> float:
    if before <= 0:
        return 0.0
    return round((1 - (after / before)) * 100, 2)


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")


def write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def write_summary(path: Path, raw_rows: list[dict[str, Any]], paired_rows: list[dict[str, Any]]) -> None:
    reductions = [row["prompt_token_reduction_pct"] for row in paired_rows]
    total_reductions = [row["total_token_reduction_pct"] for row in paired_rows]
    avg_prompt = round(statistics.mean(reductions), 2) if reductions else 0.0
    median_prompt = round(statistics.median(reductions), 2) if reductions else 0.0
    avg_total = round(statistics.mean(total_reductions), 2) if total_reductions else 0.0
    best = max(paired_rows, key=lambda row: row["prompt_token_reduction_pct"], default=None)
    worst = min(paired_rows, key=lambda row: row["prompt_token_reduction_pct"], default=None)

    lines = [
        "# Ollama Token Benchmark Summary",
        "",
        f"Generated: {datetime.now().isoformat(timespec='seconds')}",
        "",
        f"Raw calls: {len(raw_rows)}",
        f"Paired comparisons: {len(paired_rows)}",
        "",
        "## Aggregate",
        "",
        f"- Average prompt-token reduction: {avg_prompt}%",
        f"- Median prompt-token reduction: {median_prompt}%",
        f"- Average total-token reduction: {avg_total}%",
        "",
    ]

    if best:
        lines.extend(
            [
                "## Best Prompt Reduction",
                "",
                f"- Case: `{best['case_id']}`",
                f"- Repeat: `{best['repeat']}`",
                f"- Reduction: {best['prompt_token_reduction_pct']}%",
                f"- Korean prompt tokens: {best['ko_prompt_eval_count']}",
                f"- English prompt tokens: {best['en_prompt_eval_count']}",
                "",
            ]
        )
    if worst:
        lines.extend(
            [
                "## Worst Prompt Reduction",
                "",
                f"- Case: `{worst['case_id']}`",
                f"- Repeat: `{worst['repeat']}`",
                f"- Reduction: {worst['prompt_token_reduction_pct']}%",
                f"- Korean prompt tokens: {worst['ko_prompt_eval_count']}",
                f"- English prompt tokens: {worst['en_prompt_eval_count']}",
                "",
            ]
        )

    lines.extend(
        [
            "## Per Case",
            "",
            "| case | repeat | ko prompt | en prompt | prompt reduction | total reduction |",
            "| --- | ---: | ---: | ---: | ---: | ---: |",
        ]
    )
    for row in paired_rows:
        lines.append(
            f"| {row['case_id']} | {row['repeat']} | {row['ko_prompt_eval_count']} | "
            f"{row['en_prompt_eval_count']} | {row['prompt_token_reduction_pct']}% | "
            f"{row['total_token_reduction_pct']}% |"
        )
    lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


async def run(args: argparse.Namespace) -> None:
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    cases = build_cases(args.repeats)
    raw_rows: list[dict[str, Any]] = []

    async with httpx.AsyncClient(timeout=args.timeout) as client:
        for index, case in enumerate(cases, start=1):
            print(
                f"[{index}/{len(cases)}] {case.case_id} repeat={case.repeat} lang={case.language}",
                flush=True,
            )
            try:
                raw_rows.append(
                    await call_ollama(
                        client=client,
                        base_url=args.ollama_url,
                        model=args.model,
                        case=case,
                        temperature=args.temperature,
                    )
                )
            except Exception as exc:
                raw_rows.append(
                    {
                        "case_id": case.case_id,
                        "category": case.category,
                        "repeat": case.repeat,
                        "language": case.language,
                        "prompt_chars": len(case.prompt),
                        "prompt_eval_count": None,
                        "eval_count": None,
                        "total_tokens": None,
                        "latency_ms": None,
                        "model": args.model,
                        "error": str(exc),
                    }
                )
                if args.fail_fast:
                    raise

    paired_rows = pair_rows([row for row in raw_rows if not row.get("error")])
    write_jsonl(out_dir / "raw-results.jsonl", raw_rows)
    write_csv(out_dir / "paired-results.csv", paired_rows)
    write_summary(out_dir / "summary.md", raw_rows, paired_rows)

    print(f"\nWrote {out_dir / 'raw-results.jsonl'}")
    print(f"Wrote {out_dir / 'paired-results.csv'}")
    print(f"Wrote {out_dir / 'summary.md'}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Compare Korean and English prompt token counts via Ollama.")
    parser.add_argument("--model", default="gemma4:26b-a4b-it-q4_K_M")
    parser.add_argument("--ollama-url", default="http://localhost:11434")
    parser.add_argument("--out-dir", default="docs/benchmarks/results/latest")
    parser.add_argument("--repeats", nargs="+", type=int, default=[1, 3, 6])
    parser.add_argument("--temperature", type=float, default=0.0)
    parser.add_argument("--timeout", type=float, default=900.0)
    parser.add_argument("--fail-fast", action="store_true")
    return parser.parse_args()


def main() -> None:
    asyncio.run(run(parse_args()))


if __name__ == "__main__":
    main()
