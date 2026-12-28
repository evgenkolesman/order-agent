from app.agent.tool_specs import TOOLS
from app.config import settings
from app.metrics import LLM_SECONDS
from openai import OpenAI

client = OpenAI(base_url=settings.llm_base_url, api_key="local")


@LLM_SECONDS.time()
def ask_model(messages: list):
    response = client.chat.completions.create(
        model=settings.llm_model, messages=messages, tools=TOOLS)
    return response.choices[0].message