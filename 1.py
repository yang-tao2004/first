# type: ignore
import os
from openai import OpenAI

# 检查 API Key 是否设置
api_key = os.environ.get('DEEPSEEK_API_KEY')
if not api_key:
    api_key = "sk-e1b66c45f7914a7faf839df72bd3d4ae"

client = OpenAI(
    api_key=api_key,
    base_url="https://api.deepseek.com"
)

try:
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": "You are a helpful assistant"},
            {"role": "user", "content": "Hello"},
        ],
        stream=False
    )  # type: ignore

    print(response.choices[0].message.content)

except Exception as e:
    print(f"API 调用失败: {e}")
