
import os
from dotenv import load_dotenv
from huggingface_hub import InferenceClient

load_dotenv()

HF_TOKEN = os.getenv("HF_TOKEN")
HF_MODEL = os.getenv(
    "HF_MODEL",
    "Qwen/Qwen2.5-7B-Instruct"
)


def get_ai_response(prompt, system_prompt=None):

    if not HF_TOKEN:
        raise ValueError(
            "HF_TOKEN is missing. Check your .env file."
        )

    client = InferenceClient(
        model=HF_MODEL,
        token=HF_TOKEN
    )

    messages = []

    if system_prompt:
        messages.append({
            "role": "system",
            "content": system_prompt
        })

    messages.append({
        "role": "user",
        "content": prompt
    })

    response = client.chat_completion(
        messages=messages,
        max_tokens=1500,
        temperature=0.3
    )

    return response.choices[0].message.content
