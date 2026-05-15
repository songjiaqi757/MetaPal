import os
from importlib import reload

os.environ.setdefault("DEEPSEEK_API_KEY", "sk-3763c990472343749048edbe8cece233")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "MetaPal.settings")

from chat.services import llm_service

reload(llm_service)
print("Detected provider after reload:", getattr(llm_service, "_provider", None))
try:
    resp = llm_service.create_chat_completion(
        model="glm-4",
        messages=[
            {"role": "system", "content": "你是一个简短的助理。"},
            {"role": "user", "content": "请简单回复：你好。"},
        ],
        temperature=0.2,
        max_tokens=50,
    )
    print("Type of response:", type(resp))
    try:
        print("choices[0].message.content:", resp.choices[0].message.content)
    except Exception:
        print("raw dict-style response:", resp)
except Exception as e:
    print("CALL ERROR:", e)
