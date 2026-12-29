"""기획서 파일을 Claude에 보내고, 빈틈 목록을 JSON으로 받는다.

사용법: uv run python analyze.py samples/discount_v1.md
"""

import sys
from typing import Literal

import anthropic
from dotenv import load_dotenv
from pydantic import BaseModel

load_dotenv()


# 답안지 양식 (docs/gap-format.md와 같은 6개 항목)
class Gap(BaseModel):
    type: Literal["undefined_result", "business_risk"]
    conditions: list[str]
    question: str
    why: str
    evidence: list[str]
    example: str


class GapReport(BaseModel):
    gaps: list[Gap]


SYSTEM_PROMPT = """너는 기획서를 QA 관점으로 읽고 빈틈을 찾는 검토자다.

빈틈은 두 종류다.
- undefined_result: 결과가 안 정해진 경우. 규칙 여러 개가 함께 해당될 때의 결과가 없거나, 어떤 상황 자체가 기획서에 안 적혀 있다.
- business_risk: 규칙은 정해져 있지만, 그대로 가면 매출·사용자·운영에 손해가 날 수 있다.

기획서에 이미 답이 적힌 조합은 빈틈이 아니다. 찾지 못한 척하지도, 없는 빈틈을 지어내지도 마라.

항목 쓰는 규칙:
- conditions: 기획서에 나온 이름으로 짧게.
- question: 기획자가 바로 고를 수 있게 선택지를 넣는다.
- why: 무엇이 안 적혀 있는지 한 문장.
- evidence: 기획서 문장을 한 글자도 바꾸지 말고 그대로 복사한다.
- example: 실제 금액이나 상황 하나로, 해석에 따라 결과가 어떻게 갈리는지."""


def analyze(spec_text: str) -> GapReport:
    client = anthropic.Anthropic()
    response = client.messages.parse(
        model="claude-opus-5-5",
        max_tokens=16000,
        output_config={"effort": "high"},
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": f"<기획서>\n{spec_text}\n</기획서>"}],
        output_format=GapReport,
    )
    if response.stop_reason != "end_turn":
        raise RuntimeError(f"답이 끝까지 오지 않았다: stop_reason={response.stop_reason}")
    print(f"[토큰] 입력 {response.usage.input_tokens} / 출력 {response.usage.output_tokens}", file=sys.stderr)
    return response.parsed_output


if __name__ == "__main__":
    spec_text = open(sys.argv[1], encoding="utf-8").read()
    report = analyze(spec_text)
    print(report.model_dump_json(indent=2))

    # evidence가 기획서에 글자 그대로 있는지 검사 (AI가 근거를 지어냈는지)
    for i, gap in enumerate(report.gaps, 1):
        for quote in gap.evidence:
            if quote not in spec_text:
                print(f"[근거 없음] 빈틈 {i}: {quote}", file=sys.stderr)
