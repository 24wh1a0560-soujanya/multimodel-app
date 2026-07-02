from llm import ask, MODELS

QUESTION = "What is the key difference between supervised and unsupervised learning?"

for model in MODELS:
    print(f"\n=== {model} ===")
    try:
        print(ask(QUESTION, model)["text"])
    except Exception as e:
        print(f"ERROR: {e}")
