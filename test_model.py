"""Try a few models with the key in .env and print which ones work.

Run from the repository root:
    python test_model.py
"""

import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(".env", override=True)
client = OpenAI(base_url=os.getenv("LLM_BASE_URL"), api_key=os.getenv("LLM_API_KEY"))

models = [
    "gemini-3.5-flash",
    "gemini-3.5-flash-lite",
    "gemini-3.1-flash-lite",
    "gemini-flash-latest",
    "gemini-2.5-flash",
]

for model in models:
    try:
        reply = client.chat.completions.create(
            model=model, messages=[{"role": "user", "content": "Say hi"}]
        )
        print("OK  ", model, "->", reply.choices[0].message.content.strip()[:40])
    except Exception as exc:
        response = getattr(exc, "response", None)
        body = getattr(response, "text", "") or str(exc)
        print("FAIL", model, "->", body[:300].replace("\n", " "))
