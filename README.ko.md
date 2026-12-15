# Humanities Superpowers

[English](README.md) · [문서 사이트](https://icerain-cmd.github.io/humanities-superpowers/) · [설치](INSTALLATION.md) · [방법론 백서](docs/white-paper/HUMANITIES_SUPERPOWERS_WHITE_PAPER.md) · [선언문](MANIFESTO.md)

**AI 에이전트를 사용하는 인문학 연구자를 위한 구조화된 연구 스킬과 품질 게이트입니다.**

> **학술적 판단을 포기하지 않고 AI를 사용하십시오.**  
> AI 논문 대필 도구가 아니라, 학술적 판단을 지지하는 발판입니다.

Humanities Superpowers는 유창한 AI 산출물이 가장 위험해지는 순간을 늦추고 점검하도록 설계되었습니다. 연구 질문 형성, 개념 정의, 주장과 근거 연결, 반론 검토, 인용 검증, 판단 수정, 제출 가능 여부 판단을 명시적인 절차로 바꿉니다.

13개 핵심 연구 스킬과 그중 필요한 최소 경로를 선택하는 1개의 Level 3 라우터를 제공합니다. AI는 정리하고 비교하며 문제를 표시할 수 있지만, 해석, 출처 확인, 윤리적 판단, 개념적 선택, 최종 저자 책임을 대신하거나 원고의 게재 가능 상태를 보장하지 않습니다.

2.1.0 **Dual-Core**는 소프트웨어 작업을 위한 엔지니어링 코어를 검증된 연구 프로토콜 옆에 추가합니다. 2.0 **Fricturn**은 해석적 마찰, 추적 가능한 학술 판단, 인식론적 되돌림을 명시적 연구 객체로 다루었습니다. “AI는 유창성을 제공하고, 인문학은 마찰을 제공한다”는 설명은 기존 정체성, 곧 **학술적 판단을 포기하지 않고 AI를 사용한다**는 원칙을 보강합니다.

## 권장 산출물: 재투고 준비 체크리스트

이 프로젝트의 권장 산출물은 한 페이지
[재투고 준비 체크리스트](docs/RESUBMISSION_CHECKLIST.md)입니다. 심사
의견을 받은 뒤 답변서를 쓰기 전에 순서대로 확인하는 10개 항목입니다.

이는 의도적인 축소입니다. 사전등록 비교(13번 시험, 2026-12-15: 실제
원고 25쪽 1편, 가상 심사 의견 13건, 범용·체크리스트·작업대 각 3회)에서
작업대는 사전등록한 어느 지표에서도 체크리스트보다 낫지 않았습니다.
거짓 반영과 놓친 수정은 전 조건 0, 결정권 침범은 범용 3·체크리스트
1·작업대 3이었습니다. 이는 체크리스트가 더 낫다는 증명이 아니라, 더
무거운 도구를 채택할 근거가 없다는 뜻입니다. 한계(가상 심사 의견, 같은
모델, 원고 1편)를 포함한 기록은
[시험 기록](docs/evaluation/RESUBMISSION_CHECKLIST_TEST13.md)에 있습니다.

작업대·수정 지도·감사 검증기는 저장소에 남아 있으나 실험적·기본값
OFF이며 채택 근거가 없습니다. 기록과 후속 시험을 위해 유지할 뿐 사용을
권장하지 않습니다.

## 비판적 테스트 참여 요청

첫 목표는 실제 연구 프로젝트에서 하나의 연구 스킬을 시험하고, 이 프레임워크가 **지나치게 경직되었거나 기술 중심적이거나 방법론적으로 취약한 지점**을 알려 줄 인문학 연구자 10명을 모집하는 것입니다. Fricturn에서는 학술적 마찰을 잘못 판별하거나 정상적인 해석을 과도하게 형식화하거나 인간의 판단을 보존하지 못하는 지점에 대한 비판이 특히 중요합니다.

- [테스트 보고서 제출](https://github.com/icerain-cmd/humanities-superpowers/issues/new?template=test_report.yml)
- [방법론적 비판 제기](https://github.com/icerain-cmd/humanities-superpowers/issues/new?template=methodological_criticism.yml)
- [설치 문제 보고](https://github.com/icerain-cmd/humanities-superpowers/issues/new?template=installation_problem.yml)
- [자유 토론 참여](https://github.com/icerain-cmd/humanities-superpowers/discussions)

문학·역사·철학 연구자, 디지털인문학 연구자와 사서, 대학원생, 비영어권 연구자의 참여를 특히 환영합니다. 공개되지 않은 원고, 개인정보, 심사자 신원, 저작권이 있는 원문은 게시하지 말고 익명화한 설명과 최소한의 인용만 사용하십시오.

<p align="center"><img src="assets/research-pipeline.svg" alt="연구 질문에서 제출 게이트까지의 연구 파이프라인" width="100%"></p>

## 빠른 시작

```bash
git clone https://github.com/icerain-cmd/humanities-superpowers.git
cd humanities-superpowers
python3 scripts/validate_repository.py
```

Windows에서 `python3` 명령을 찾지 못하면 `python`을 사용하십시오.

`skills/` 폴더를 사용하는 에이전트의 스킬 디렉터리에 복사하거나 [INSTALLATION.md](INSTALLATION.md)를 따르십시오.

예시 명령:

> Humanities Superpowers를 사용해 인공자연과 플랫폼 미학에 관한 연구 질문을 만들어라. 확인된 근거, 해석, 추론, 가설, 미확인 사항을 구분하고 출처를 만들지 마라.

전체 작업 흐름을 실행하려면 다음과 같이 요청할 수 있습니다.

> `workflows/write-a-paper.md`를 따르되, 각 품질 게이트에서 멈추고 다음 단계로 가기 전에 해결되지 않은 위험을 보고하라.

## 검증 및 호환 상태

**실제 설치·검증 완료:** Claude Code, OpenAI Codex.

**설치 안내는 제공하지만 독립적인 로딩 검증은 미완료:** Cursor.

그 밖의 Markdown 기반 에이전트에서도 수동으로 사용할 수 있으나 호환성을 보장하지 않습니다. 검증된 프로젝트 구조, 파일 수 확인법, 원본을 읽기 전용으로 보존하는 파일럿 절차는 [INSTALLATION.md](INSTALLATION.md)를 참조하십시오.

## 핵심 원칙

- **문장보다 연구가 먼저다.**
- **자신감보다 근거가 우선한다.**
- **모른다는 표시는 허위 완성보다 낫다.**
- **개념은 계보와 경계를 가져야 한다.**
- **완료는 선언이 아니라 검증되어야 한다.**
- **충돌을 소리 없이 조화시키지 않는다.**
- **새로운 지식은 이전 탐구를 다시 열 수 있다.**

자세한 이론적 설명은 [방법론 백서](docs/white-paper/HUMANITIES_SUPERPOWERS_WHITE_PAPER.md), [프로젝트 철학](docs/PHILOSOPHY.md), [설계 원칙](docs/DESIGN_PRINCIPLES.md)에서 확인할 수 있습니다.

## 13개 핵심 연구 스킬 + 1개 Level 3 라우터

<p align="center"><img src="assets/skill-map.svg" alt="13개 핵심 연구 스킬 지도" width="100%"></p>

1. 연구 질문 형성
2. 논증 범위 설정
3. 개념 계보 작성
4. 선행연구 대화 구조화
5. 인문학 논증 설계
6. 정밀 읽기
7. 연구자 논증 구조화
8. 논증 스트레스 테스트
9. 인용 감사
10. 용어 일관성 점검
11. 원고 심사
12. 심사의견 대응
13. 제출 전 최종 검증

각 스킬은 호출 조건, 필수 입력, 절차, 중단 신호, 허위 생성 방지 규칙, 완료 기준, 출력 형식, 다음 단계로 구성됩니다.

별도의 `using-humanities-superpowers` 라우터가 연구 상태를 진단하고 13개 핵심 연구 스킬 가운데 필요한 경로를 선택합니다. 따라서 저장소에는 13개 핵심 연구 스킬과 1개 라우터, 모두 14개의 `SKILL.md` 파일이 있습니다.

## 연구 품질 게이트

<p align="center"><img src="assets/quality-gates.svg" alt="연구 품질 게이트와 판정" width="100%"></p>

게이트는 `PASS`, `CONDITIONAL PASS`, `FAIL` 중 하나를 반환합니다. 필요한 근거나 판단이 없으면 실패해야 합니다. 실패는 시스템 오류가 아니라 미해결 학술 위험을 숨기지 않는 장치입니다.

## 인간과 AI의 책임 구분

AI는 자료를 정리하고 비교하며 논증을 점검하고 위험을 표시할 수 있습니다. 연구의 중요성, 해석, 출처 검증, 윤리, 개념적 선택, AI 사용 공개와 최종 저자 책임은 연구자에게 남습니다.

## 예제

[Artificial Nature and Platform Mediation](examples/concept-paper-example/README.md) 예제는 연구 브리프부터 최종 검증까지 진행됩니다. 최종 결과는 의도적으로 `FAIL`입니다. 검증된 출처 묶음이 없기 때문에 제출 가능 판정을 거부합니다.

집중 예제:

- [논증 지도](examples/argument-map-example/README.md)
- [용어 일관성 감사](examples/terminology-audit-example/README.md)
- [충돌하는 근거](examples/conflicting-evidence-example/README.md)
- [경쟁 해석](examples/rival-interpretation-example/README.md)
- [인식론적 되돌림](examples/epistemic-return-example/README.md)
- [판단 이력](examples/judgment-history-example/README.md)

## Fricturn 프로토콜

Fricturn은 출처 검증과 근거적 지위를 분리하고, AI 추천과 연구자 결정을 별도로 기록하며, 해석 이력과 변경된 의존성에 따른 gate 유효성을 보존합니다. [v2 명세](docs/specification/v2/README.md)와 [Humanities Engineering](docs/methodology/HUMANITIES_ENGINEERING.md)을 참조하십시오.

## Dual-Core: 인문학 코어 + 엔지니어링 코어

2.1.0에서 연구 프로토콜 옆에 두 번째 코어가 추가되었습니다.

인문학 코어는 그대로입니다. 13개 연구 스킬과 라우터, 동일한 gate, historical status와 current validity의 분리, 그리고 연구자의 판단 권한이 유지됩니다. 엔지니어링 코어는 [`obra/superpowers`](https://github.com/obra/superpowers) 6.3.0(MIT, Copyright (c) 2025 Jesse Vincent)의 일부를 **수정 없이** vendoring한 것입니다. 14개 중 10개 스킬을 가져왔고, import commit과 스킬별 해시, 제외한 스킬의 이유를 `vendor/obra-superpowers/PROVENANCE.json`에 기록했습니다.

```text
                  Router
                     |
        -----------------------------
        |             |             |
     RESEARCH       CODE        HYBRID
        |             |             |
   인문학 코어     엔지니어링 코어    두 코어 모두
```

라우터는 두 축으로 동작합니다.

- **도메인** — `RESEARCH`, `CODE`, `HYBRID`. 인용 검토는 research, 여백 수정은 code, 인용 검증기 자체를 고치는 일은 hybrid입니다. 연구 산출물이 만들어지는 방식을 바꾸는 코드 변경은 영향을 받는 gate를 무효화할 수 있습니다.
- **위험도** — code/hybrid 작업에 대해 `QUICK`, `STANDARD`, `STRICT`를 적용합니다. 키워드가 아니라 되돌릴 수 있는지, 영향 범위, 권한 경계, 영속성, 계약 표면, 환경, 실패 비용, 불확실성으로 판정합니다. 국소적 수정은 작게 유지하고, SYSTEM 소유 예약 작업은 `STRICT`가 됩니다.

무인 작업은 `WORKING`, `WAITING_INPUT`, `WAITING_PRIVILEGE`, `BLOCKED`, `ERROR`, `DONE` 중 하나를 보고합니다. `DONE`은 완료 검증 기록이 있을 때만 가능하고, `WAITING_PRIVILEGE`는 에이전트가 넘을 수 없는 권한 경계를 명시합니다. 역할 기반 `PLANNER`/`IMPLEMENTER`/`REVIEWER`/`ESCALATION_REVIEWER` 사이의 인계는 `WORK_PACKAGE`와 `EVIDENCE_PACKAGE`로 이루어지며, 모델 이름은 교체 가능한 운용 profile에만 등장합니다.

작업자 상태는 계약이며 런타임이 아닙니다. Telegram이나 Hermes 같은 알림 런타임은 아직 구현되지 않았습니다.

### 2.1.0이 주장하지 않는 것, 그리고 실측 결과

2.1.0은 체계적인 엔지니어링 워크플로를 제공합니다. 이것은 기능에 대한 설명이며 효과에 대한 주장이 아닙니다.

효과 평가를 수행했습니다 — 단일 모델, 저자가 라벨링한 6개 픽스처, 조건당 2회 반복, 3개 트랙 분리. **이 결과는 HSP-v2를 기본값으로 켜는 것을 지지하지 않습니다.**

| 코어 | 평가 후 상태 |
|---|---|
| 연구 코어 | `EXPERIMENTAL_ONLY` — 대조군과의 차이는 픽스처 1개·반복 1회에서만 나타났고 재현되지 않았으며 토큰 비용도 동일했습니다 |
| 엔지니어링 코어(단일 응답 계약) | `REJECT_CURRENT_DESIGN` — 1회 응답으로 작업·증거 패키지를 요구하는 계약이 제대로 산출되지 않았고, 실행하지 않은 검증을 수행했다고 서술하는 결과를 낳았습니다 |
| 엔지니어링 코어(도구 사용 형태) | `EXPERIMENTAL_ONLY` — 두 조건 모두 검증 주장이 실제 도구 증거에 연결되었으나 이점은 좁았고 토큰이 약 4분의 1 더 들었습니다 |

**기본 정책: `OFF`.** 외부 근거가 결론을 좌우하는 작업 — 인용·출처 검증, 파일·설정 검증, 테스트 실행 검증, 근거가 없을 때 결론을 보류하는 것이 결론을 내는 것보다 중요한 작업 — 에서만 선택적으로 켭니다. 일반 글쓰기, 일반 코딩, 단순 질의의 기본값으로는 정당화되지 않습니다.

이 릴리스는 어느 코어에 대해서도 코딩 품질 향상, 결함 감소, 토큰 절감, 연구 품질 향상을 주장하지 않습니다. 세 트랙은 의도적으로 분리해 다룹니다. 실측 수치, 반복 안정성 분석, 과거 벤치마크와 현재 하네스 벤치마크의 구분, evidence-before-claim 원칙은 [docs/evaluation/EFFECTIVENESS_AND_OPERATING_POLICY.md](docs/evaluation/EFFECTIVENESS_AND_OPERATING_POLICY.md)에 기록했습니다. 하네스 설명은 [docs/evaluation/HSP_COMPARISON_HARNESS.md](docs/evaluation/HSP_COMPARISON_HARNESS.md)와 [docs/evaluation/TOOL_USE_BENCHMARK.md](docs/evaluation/TOOL_USE_BENCHMARK.md)를 참조하십시오.

## 보장하지 않는 것

이 프로젝트는 진실, 독창성, 게재, 인용 정확성을 보장하지 않습니다. AI를 자율적인 학자로 만들지도 않습니다. 설계 의도는 근거와 해석, 추론과 가설, 확인과 미확인을 분리하여 연구자가 검토해야 할 위험을 드러내는 것입니다.

이 의도는 아직 측정된 결과가 아닙니다. 이 저장소에는 그 주장을 시험할 통제 비교 하네스가 포함되어 있고, 수행한 평가는 [docs/evaluation/EFFECTIVENESS_AND_OPERATING_POLICY.md](docs/evaluation/EFFECTIVENESS_AND_OPERATING_POLICY.md)에 기록했습니다. 측정하지 않은 지표는 `NOT_MEASURED`로 남습니다. 저장소 검증과 설치 검증의 통과는 내부 정합성을 보여 줄 뿐, 연구 성과의 향상을 입증하지 않습니다.

## 기원과 독립성

이 프로젝트는 코딩 에이전트를 위한 조합형 스킬 방법론인 Jesse Vincent의 [`obra/superpowers`](https://github.com/obra/superpowers)에서 구조적 영감을 받았습니다. 그러나 인문학 연구 절차와 스킬 본문은 독립적으로 설계되었습니다.

Jesse Vincent, Prime Radiant 또는 Superpowers 프로젝트와 제휴·승인·공동 관리 관계가 아닙니다. 자세한 내용은 [ACKNOWLEDGMENTS.md](ACKNOWLEDGMENTS.md), [DIFFERENCES.md](DIFFERENCES.md), [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)를 참조하십시오.

## 저자

**이용욱(Lee Yong Wook)** · 전주대학교  
GitHub: [`@icerain-cmd`](https://github.com/icerain-cmd) · [icerain@jj.ac.kr](mailto:icerain@jj.ac.kr)

MIT License로 공개합니다.

기여 전에 [CONTRIBUTING.md](CONTRIBUTING.md)를 읽어 주십시오. 인용 정보는 [CITATION.cff](CITATION.cff), 라이선스 전문은 [LICENSE](LICENSE)에서 확인할 수 있습니다.

## 연구 오케스트레이션

Level 3 라우터는 현재 연구 상태를 진단하고, 필요한 최소 스킬 경로를 선택하며, 실패한 게이트를 숨기지 않고 중단·되돌림의 근거로 사용합니다. 명시적인 세션 기록으로 작업을 이어갈 수 있지만, 그 기록을 학술적 근거로 취급하지 않습니다.

- [연구 상태 머신](docs/orchestration/RESEARCH_STATE_MACHINE.md)
- [라우팅과 되돌림](docs/orchestration/ROUTING_AND_ROLLBACK.md)
- [세션 메모리](docs/orchestration/SESSION_MEMORY.md)

## 문서 사이트

공개 문서는 [icerain-cmd.github.io/humanities-superpowers](https://icerain-cmd.github.io/humanities-superpowers/)에서 볼 수 있습니다. MkDocs Material로 구성되며 `main` 브랜치에서 GitHub Actions를 통해 배포됩니다.

## 공개 릴리스 상태

현재 릴리스 노트는 [v2.1.0 — Dual-Core](docs/release/RELEASE_NOTES_v2.1.0.md)입니다. 이전 노트([v2.0.0 — Fricturn](docs/release/RELEASE_NOTES_v2.0.0.md), [v1.0.0](docs/release/RELEASE_NOTES_v1.0.0.md))와 최종 공개 체크리스트는 [`docs/release/`](docs/release/)에서 확인할 수 있습니다.

## SNS 공개문 모음

- [SNS 공개문 모음](docs/social-media-kit/README.md)
