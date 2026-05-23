import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    api_key=os.getenv("MODELSCOPE_API_KEY"),
    base_url=os.getenv("OPENAI_API_BASE")
)

try:
    response = client.chat.completions.create(
        model=os.getenv("MODEL_NAME"),
        messages=[{"role": "user", "content": "你好"}],
        max_tokens=50
    )
    print("✅ API 连接成功！")
    print("回复:", response.choices[0].message.content)
except Exception as e:
    print("❌ API 连接失败:", str(e))
