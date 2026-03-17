from openai import OpenAI


PROMPT_TEMPLATE = """
You are analyzing a monitored webpage.

Task:
1. Identify the meaningful changes.
2. Ignore cosmetic wording changes if they do not affect business meaning.
3. Focus on price, availability, product title, features, dates, offers, or key statements.
4. Return a short business-style summary in plain text.
5. If the change is minor, say that clearly.

Previous text:
{old_text}

Current text:
{new_text}

Diff preview:
{diff_preview}
""".strip()


def trim_text(text: str, limit: int = 4000) -> str:
    return text[:limit]


def build_ai_summary(
    old_text: str,
    new_text: str,
    diff_preview: str,
    api_key: str,
    model: str,
) -> str:
    client = OpenAI(api_key=api_key)
    prompt = PROMPT_TEMPLATE.format(
        old_text=trim_text(old_text),
        new_text=trim_text(new_text),
        diff_preview=trim_text(diff_preview, 2500),
    )

    response = client.responses.create(
        model=model,
        input=prompt,
    )
    return (response.output_text or "").strip()
