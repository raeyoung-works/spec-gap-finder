# spec-gap-finder

기획서를 넣으면 AI가 빈틈을 찾아 근거와 함께 보여 주는 서비스입니다. (만드는 중)

- **규칙이 겹치는데 결과가 안 정해진 빈틈** — 예: 구독자 30% 할인, 신규 기능 결제자 50% 할인 → 둘 다 해당하면 몇 %?
- **정책이 비즈니스를 해칠 위험** — 예: 신규 기능 할인이 더 커서 구독자가 빠질 수 있음

## 실행

```bash
uv sync
cp .env.example .env   # ANTHROPIC_API_KEY 입력
uv run python analyze.py samples/discount_v1.md   # 빈틈 JSON 출력
```
