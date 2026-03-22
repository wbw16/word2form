import json
import os
from typing import Any, Dict

from dotenv import load_dotenv
from openai import OpenAI

from prompts import STAGE1_SYSTEM_PROMPT, build_stage1_user_prompt
from schemas import STAGE1_JSON_SCHEMA


def _load_env() -> None:
    load_dotenv()


def get_llm_client() -> OpenAI:
    _load_env()

    api_key = os.getenv("LLM_API_KEY")
    base_url = os.getenv("LLM_BASE_URL")

    if not api_key:
        raise ValueError("缺少 LLM_API_KEY，请在 .env 中配置")

    if not base_url:
        raise ValueError("缺少 LLM_BASE_URL，请在 .env 中配置")

    return OpenAI(api_key=api_key, base_url=base_url)


def get_model_name() -> str:
    _load_env()
    model_name = os.getenv("LLM_MODEL_NAME")
    if not model_name:
        raise ValueError("缺少 LLM_MODEL_NAME，请在 .env 中配置")
    return model_name


def extract_semantic_schema(word_text: str) -> Dict[str, Any]:
    client = get_llm_client()
    model_name = get_model_name()

    response = client.chat.completions.create(
        model=model_name,
        messages=[
            {"role": "system", "content": STAGE1_SYSTEM_PROMPT},
            {"role": "user", "content": build_stage1_user_prompt(word_text)},
        ],
        response_format={
            "type": "json_schema",
            "json_schema": STAGE1_JSON_SCHEMA,
        },
        temperature=0,
    )

    content = response.choices[0].message.content
    if not content:
        raise ValueError("模型未返回内容")

    return json.loads(content)