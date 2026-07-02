import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    api_key=os.environ["OPENROUTER_API_KEY"],
    base_url="https://openrouter.ai/api/v1",
)

MODELS = [
    "deepseek/deepseek-r1",
    "meta-llama/llama-3.3-70b-instruct",
    "perplexity/sonar",
    "qwen/qwen3-235b-a22b",
]

# USD per 1 million tokens — verify current rates at openrouter.ai/models
PRICES = {
    "deepseek/deepseek-r1":     {"in": 0.55,  "out": 2.19},
    "meta-llama/llama-3.3-70b-instruct": {"in": 0.10, "out": 0.10},
    "perplexity/sonar":                {"in": 1.00, "out": 1.00},
    "qwen/qwen3-235b-a22b":     {"in": 0.60,  "out": 2.40},
}


def ask(question, model):
    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": question}],
        max_tokens=512,
    )
    return {
        "text": response.choices[0].message.content,
        "in_tokens": response.usage.prompt_tokens,
        "out_tokens": response.usage.completion_tokens,
    }
