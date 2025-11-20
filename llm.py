import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def call_llm(system_prompt: str, messages: list, temperature: float = 0.4) -> str:
    """
    Very small helper to call the LLM with standard parameters.
    :param system_prompt:
    :param messages:
    :param temperature:
    :return:
    """

    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[{"role": "system", "content": system_prompt}] + messages,
        temperature=temperature,
    )
    return response.choices[0].message.content
