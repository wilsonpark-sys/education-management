---
작성일: 2026-11-13
수정일: 2026-12-02
---

## 1. LLM Foundation

입력 맥락의 품질이 결과에 미치는 영향을 이해하고, 필요한 맥락과 모델·추론 수준을 선택하며, 모델의 지식 범위와 외부 정보가 필요한 이유를 이해한다.

### 1.1. GIGO — 좋은 Context

“LLMs require good input context to produce useful outputs.” — Andrew Ng

좋은 결과를 얻으려면 업무에 필요한 정확하고 관련성 있는 맥락을 제공해야 한다는 점에서 출발한다.

![컨텍스트 윈도우와 오염·Rot](도식/u1_context_window.svg)

- **Context Window — 컨텍스트 윈도우:** 한 번의 응답 생성에서 다룰 수 있는 맥락의 범위와 한계. 지시, 대화 이력, 자료, 도구 실행 결과 등이 공간을 사용하며 출력에도 공간이 필요하다.
- **Context Pollution — 컨텍스트 오염:** 관련 없는 대화나 도구 결과가 쌓이거나, 오래된 정보·잘못된 가정·상충하는 지시가 맥락에 남아 필요한 정보의 활용과 결과를 흐리는 문제. 불필요한 내용은 컨텍스트 공간도 차지한다.
- **Context Rot — 긴 맥락에서의 성능 저하:** 컨텍스트가 길어질수록 그 안의 필요한 정보를 정확히 찾고 활용하는 능력이 떨어질 수 있는 현상. 컨텍스트 오염과 겹쳐 나타날 수 있으며, 윈도우가 꽉 차기 전에도 발생할 수 있다.
- **맥락 정리의 기본 조작:** 대화가 길어지거나 방향이 틀어졌을 때 새 대화를 시작하거나, 이전 메시지를 고쳐 다시 보내 잘못된 흐름을 맥락에서 걷어낸다. 더 다양한 정리 방법은 3단원에서 다룬다.

핵심 메시지: 필요한 맥락을 정확하게 제공하고, 불필요하거나 오래된 맥락은 정리한다. 맥락은 많이 넣는 것보다 현재 업무에 필요한 정보를 잘 남기는 것이 중요하다.

### 1.2. 모델과 추론 수준

![모델 선택과 추론 수준](도식/u1_model_vs_reasoning.svg)

- **모델 선택:** 같은 서비스 안에서도 사용할 모델을 선택할 수 있다는 개념과 실제 선택 화면 이해
- **모델 간 차이:** 업무 수행 특성, 응답 속도, 비용 등의 차이를 비교하는 관점
- **추론 수준 선택:** 선택한 모델에서 지원하는 경우, 추론에 들이는 노력을 조절한다는 개념
- **두 선택의 구분:** 모델을 바꾸는 것과 같은 모델의 추론 수준을 조절하는 것의 차이

모델명은 실제 사용 환경의 사례로 익히고, 특정 이름이나 고정된 성능 순위를 암기하는 방식으로 구성하지 않는다.

### 1.3. 지식 컷오프

![지식 컷오프](도식/u1_knowledge_cutoff.svg)

- **Knowledge Cutoff — 지식 컷오프:** 모델의 학습 지식에 기준 시점이 있다는 개념
- 모델의 학습 지식과 현재 제공된 자료·검색 결과의 구분
- 최신 정보나 모델이 학습하지 않은 사내 정보는 별도의 자료 제공·검색·조회로 보완

### 도달 기준 — 제안

- 입력 맥락의 부족·오염과 지식 컷오프를 구분해 설명할 수 있다.
- 필요한 맥락을 제공하고, 불필요하거나 잘못된 맥락을 정리할 수 있다.
- 모델 선택과 추론 수준 선택을 구분하고 자신의 업무에 적용해볼 수 있다.

### 참고 자료

**1.1. GIGO — 좋은 Context**

- [Effective context engineering for AI agents](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents) — Anthropic
- [Context windows](https://platform.claude.com/docs/en/build-with-claude/context-windows) — Claude Docs
- [Prompt engineering overview](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/overview) — Claude Docs
- [Prompt engineering](https://developers.openai.com/api/docs/guides/prompt-engineering) — OpenAI API Docs

**1.2. 모델과 추론 수준 · 1.3. 지식 컷오프**

- [Models overview](https://platform.claude.com/docs/en/models/overview) — Claude Docs
- [Extended thinking](https://platform.claude.com/docs/en/build-with-claude/extended-thinking) — Claude Docs
- [Models](https://developers.openai.com/api/docs/models) — OpenAI API Docs
- [Reasoning models](https://developers.openai.com/api/docs/guides/reasoning) — OpenAI API Docs
