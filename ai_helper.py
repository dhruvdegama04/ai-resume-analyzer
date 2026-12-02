import re

import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))


def review_resume(resume_text):
    reply = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {
                "role": "system",
                "content": "You are a friendly resume reviewer for fresh graduates. Give a short review: 3 strengths, 3 improvements, and a score out of 10. Keep it simple.",
            },
            {"role": "user", "content": resume_text},
        ],
    )
    return reply.choices[0].message.content


if __name__ == "__main__":
    print(review_resume("Dhruv Prajapati, BCA graduate. Skills: Python, HTML, CSS. Learning Django."))

def chat_reply(message, history=None):
    messages = [
        {
            "role": "system",
            "content": "You are Dhruv's AI Assistant, built by Dhruv. Never say you are ChatGPT. Keep answers clear and short.",
        }
    ]
    for item in (history or [])[-10:]:
        if item.get("role") in ("user", "assistant"):
            messages.append({"role": item["role"], "content": item["content"]})
    messages.append({"role": "user", "content": message})
    if any(2304 <= ord(c) <= 2431 for c in message):
        messages[0]["content"] += " The user wrote in Hindi script, so reply in Hindi using Devanagari script."
    elif any(2688 <= ord(c) <= 2815 for c in message):
        messages[0]["content"] += " The user wrote in Gujarati script, so reply in Gujarati using Gujarati script."
    else:
        messages[0]["content"] += " The user did not use Devanagari or Gujarati script. Reply ONLY in English using English letters. Never use Devanagari or Gujarati script."
    reply = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=messages,
    )
    return reply.choices[0].message.content

def image_reply(message, image_b64, mime_type):
    reply = client.chat.completions.create(
        model="qwen/qwen3.8-27b",
        max_tokens=1500,
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": "Reply in English using English letters, in a short answer. " + (message or "Describe this image.")},
                    {
                        "type": "image_url",
                        "image_url": {"url": "data:" + mime_type + ";base64," + image_b64},
                    },
                ],
            }
        ],
    )
    return reply.choices[0].message.content