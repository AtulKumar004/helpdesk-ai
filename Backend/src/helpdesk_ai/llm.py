from typing import Any

from anthropic import Anthropic
from dotenv import load_dotenv
from langfuse.openai import OpenAI

load_dotenv()

openai_client = OpenAI()
claude_client = Anthropic()


def complete(
    prompt: str, model: str, system_prompt: str = "You are a helpful assistant."
) -> Any:
    if not model:
        raise ValueError("model must be a non-empty model name")
    
    print("===run===")
    if model.startswith("claude"):
        resp = claude_client.messages.create(
            model=model,
            # max_tokens=max_tokens,
            system=system_prompt,
            messages=[{"role": "user", "content": prompt}],
        )
        print("resp claude ===>", resp)
        return resp
    elif model.startswith("gpt"):
        resp = openai_client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt},
            ],
        )
        print("resp open ai ===>", resp)
        return resp

    raise ValueError(f"Unsupported model: {model}")


if __name__ == "__main__":
    prompt = (
        "Explain what RAG is, its advantages and disadvantages, "
        "and give a one-sentence definition of RAG."
    )

    default_model = "gpt-4o-mini"
    complete(prompt, default_model)
