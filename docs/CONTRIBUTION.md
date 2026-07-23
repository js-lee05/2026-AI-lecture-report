# 내가 기여한 부분

> 4인 팀 프로젝트(NLP 과제, 4주)에서 본인은 **P2 분석 엔진**(`src/analyze/`)을 주로 담당했고,
> 초반에는 **P1 전처리·정제**(`src/preprocess/`, `src/refine/`) 일부에도 참여했다.
> 아래는 원 저장소 커밋 이력으로 확인되는 본인 작업만 정리한 것이며, 팀 전체 산출물과
> 본인 몫을 구분하기 위해 이 문서를 따로 둔다. 체크리스트·스키마의 최초 골격과 hybrid
> 분석의 정확도 검증 실험은 다른 팀원이 설계했고, 본인은 그 위에서 아래 작업을 진행했다.

## 1. 전처리·정제 안정화 (초기 합류, 이슈 #5)

분석 엔진에 들어가기 전 단계인 화자 병합·정제 로직의 경계 처리 버그를 수정했다.

- `src/preprocess/merge.py` — 문장이 미완성 어미로 끝나는 경우를 감지해 발화 병합 조건을 강화. STT 특성상 문장이 중간에 끊기는 경우가 많아, 병합 없이는 다음 분석 단계에서 불완전한 문장이 그대로 넘어가는 문제가 있었다.
- `src/refine/sectionize.py` — 섹션 경계에서 문맥이 끊기지 않도록 오버랩 윈도우를 추가하고, 정제 모델에 넘길 때 문맥용(CTX)과 본문(MAIN)을 구분해 태깅.
- `src/refine/refine.py`, `refine/prompts.py` — 정제 모델 호출이 실패해 fallback 경로를 타는 경우, CTX(문맥용) 블록이 실제 `clean_text`에 섞여 들어가는 버그를 발견해 수정하고, 프롬프트에 경계 복원 지시를 강화.

## 2. 분석 엔진 초기 구축 참여 (이슈 #13)

18개 평가 항목을 채점하는 분석 엔진(`src/analyze/`)의 다음 부분을 구현했다.

- `checklist.py` — 8개 항목의 평가 기준을 구체화(나머지 항목은 팀원이 작성한 골격 위에 확장).
- `prompts.py` — 항목별 채점 가이드와, LLM이 근거 없이 점수를 매기지 않도록 하는 교차검증 프롬프트를 추가.
- `metrics.py` — 규칙으로 채점 가능한 전역 항목(문장 완결성 등)에 대한 결정적 채점 로직 추가.
- `engine.py` — 근거 인용 검증, 항목별 점수 추적(scoring_trace), 교차검증, 토큰 초과 시 관련 문맥 확장 로직 추가.
- `scripts/run_analyze_local.py`, `scripts/inspect_context_quality.py`, `scripts/inspect_tagging_quality.py` — 실행 진입점에 호출 추정치·N/A·채점 강등 집계 표시를 추가하고, 태깅/문맥 품질을 사람이 검수할 수 있는 스크립트를 작성.
- `docs/SCHEMA.md` — `analysis.jsonl`에 `scoring_trace`·`routing` 필드를 추가해 계약 문서화.

## 3. 18항목 신기준 마이그레이션 + Hybrid 경로 승격 (이슈 #32)

중간에 강의 품질 평가 기준(체크리스트 PDF)이 바뀌면서, 기존 18항목 구조를 새 카테고리(C1~C5) 구성으로 옮기는 작업을 진행했다.

- `checklist.py`, `engine.py` — 삭제/추가/이동된 항목 키를 새 기준에 맞게 반영하고, 라우팅 로직을 새 카테고리 구조에 맞게 조정.
- `src/analyze/hybrid.py`, `scripts/run_hybrid_eval.py` — 다른 팀원이 실험 스크립트로 검증한 hybrid(정량 4항목 + holistic 14항목) 분석 방식을, 재사용 가능한 모듈(`hybrid.py`)로 리팩터링하고 `run_analyze_local.py`의 **기본 실행 경로**로 전환. 기존 RAG 기반 경로는 회귀 비교용으로 `--legacy` 옵션에 보존.
- `docs/SCHEMA.md` — 새 라우팅 방식(`routing.method`: `raw_metric` / `holistic_fullcontext`)과 근거(evidence) 형식 확장을 문서화.
- 파싱 실패(응답 잘림) 문제를 진단해 `--max-tokens` 옵션과 기본값(8000)을 추가.

설계 배경(왜 RAG에서 hybrid로 바꿨는지)은 [methodology/hybrid-analysis-design.md](methodology/hybrid-analysis-design.md) 참고.

## 4. 채점 가이드 고도화 (이슈 #40, #42)

신기준 반영 이후 실제 채점 결과를 검토해 C2(강의 구조) 항목의 `structure`·`emphasis` 채점 기준을 더 정교화하고, 공통 가이드를 프롬프트에 전역 주입하도록 개선했다.

---

### 요약

| 영역 | 담당 모듈 | 비고 |
|---|---|---|
| 분석 엔진 | `src/analyze/{checklist,prompts,metrics,engine}.py` | 기준 설계·근거검증·교차검증 로직 |
| 신기준 마이그레이션 | `src/analyze/hybrid.py`, `run_analyze_local.py` | 검증된 실험 결과를 프로덕션 기본 경로로 전환 |
| 전처리·정제 | `src/preprocess/merge.py`, `src/refine/{sectionize,refine}.py` | 경계 처리 버그 수정 |
| 문서 | `docs/SCHEMA.md` | 분석 결과 스키마 계약 |

나머지 모듈(`src/refine/` 정제·태깅, `src/scoring/`, `src/report/`, `service/`, `deploy/`)은 팀원이 담당했다. 전체 시스템 구조는 [README](../README.md)를 참고.
