"""포트폴리오 스크린샷용 더미 강의 분석 데이터 생성.

실제 분석 파이프라인을 거치지 않고, 체크리스트(src/analyze/checklist.py)의 항목별
예시 문장(exemplar — 원래도 실제 강의 발화가 아닌 합성 문장)을 근거로 재사용해
가상 강사·가상 강의 3세션치 analysis 행을 만든다. src/, service/ 등 실제 제품
코드와는 무관한 포트폴리오 전용 스크립트다.

사용법(저장소 루트에서):
    LECTURE_DEV_USER=demo@test.com python tools/screenshot-fixtures/generate_dummy_report.py
"""
from __future__ import annotations

import os
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from service import store, workspace as wsmod  # noqa: E402
from src.analyze.checklist import CHECKLIST, ITEM_EXEMPLARS  # noqa: E402

DEV_EMAIL = os.environ.get("LECTURE_DEV_USER", "demo@test.com")
DEV_USER = {"uid": f"dev:{DEV_EMAIL}", "email": DEV_EMAIL, "name": "demo"}

INSTRUCTOR = "데모 강사"
SUBJECT = "SQL 데이터베이스 입문 (데모)"
DATES = ["2026-03-13", "2026-03-18", "2026-03-25"]

_VERDICT = {5: "우수", 4: "양호", 3: "보통", 2: "미흡", 1: "없음"}
_FALLBACK_QUOTE = "이 부분은 더미 예시 발화입니다."


def _rows_for_date(seed: int) -> list[dict]:
    rng = random.Random(seed)
    rows = []
    for item in CHECKLIST:
        key = item["key"]
        score = rng.choice([2, 3, 4]) if item["weight"] == "low" else rng.choice([3, 4, 4, 5])
        quotes = ITEM_EXEMPLARS.get(key) or [_FALLBACK_QUOTE]
        rows.append({
            "item_key": key,
            "category": item["category"],
            "score": score,
            "verdict": _VERDICT[score],
            "evidence": [{"time": f"{rng.randint(9, 17):02d}:{rng.randint(0, 59):02d}",
                          "quote": rng.choice(quotes)}],
            "metric": ({"name": "filler_rate", "value": round(rng.uniform(0.02, 0.06), 3)}
                       if item["eval_type"] == "metric" else None),
            "comment": "더미 데이터 — 포트폴리오 스크린샷용(실제 강의 데이터 아님)",
            "routing": {"method": "raw_metric" if item["eval_type"] == "metric"
                        else "holistic_fullcontext"},
        })
    return rows


def main() -> None:
    ws = wsmod.create_workspace("데모 워크스페이스", DEV_USER, now="2026-03-13T00:00:00+09:00")
    rpt = store.create_report(SUBJECT, instructor=INSTRUCTOR, mode="single",
                               created_at="2026-03-13T00:00:00+09:00", base=ws.reports_dir)
    for i, d in enumerate(DATES):
        rpt.add_session(date=d, session="종일", subject=SUBJECT,
                         source_file=f"{d}_demo.txt", rows=_rows_for_date(seed=i),
                         chunks=[], added_at=f"{d}T00:00:00+09:00")
    print(f"더미 보고서 생성 완료: {rpt.dir}")
    print(f"확인: LECTURE_DEV_USER={DEV_EMAIL} streamlit run service/app.py --server.port 8503")


if __name__ == "__main__":
    main()
