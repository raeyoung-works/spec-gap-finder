"""1월 1주차: Claude API에 "안녕"을 한 번 보내고 답을 받는다."""

import anthropic
from dotenv import load_dotenv

load_dotenv()  # .env 파일의 ANTHROPIC_API_KEY를 읽는다

client = anthropic.Anthropic()

response = client.messages.create(
    model="claude-opus-5-5",
    max_tokens=1024,
    messages=[{"role": "user", "content": "안녕"}],
)

text = next(block.text for block in response.content if block.type == "text")
print(text)
print(f"\n[토큰] 입력 {response.usage.input_tokens} / 출력 {response.usage.output_tokens}")
