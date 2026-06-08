"""LLM adapter used by chat and digital human flows.

DeepSeek is called through its OpenAI-compatible API. ZhipuAI remains a fallback
when the optional zhipuai package is installed.
"""

import importlib

from django.conf import settings


_provider = None
_openai = None
_zhipuai = None


def _load_openai():
    global _openai
    if _openai is None:
        _openai = importlib.import_module("openai")
    return _openai


def _load_zhipuai():
    global _zhipuai
    if _zhipuai is None:
        _zhipuai = importlib.import_module("zhipuai")
    return _zhipuai


def _deepseek_completion(model, messages, temperature, top_p, max_tokens):
    openai_mod = _load_openai()
    client = openai_mod.OpenAI(
        api_key=settings.DEEPSEEK_API_KEY,
        base_url=getattr(settings, "DEEPSEEK_BASE_URL", "https://api.deepseek.com"),
    )
    chosen_model = (
        getattr(settings, "DEEPSEEK_MODEL", "deepseek-chat")
        if "glm" in str(model).lower()
        else model
    )
    return client.chat.completions.create(
        model=chosen_model,
        messages=messages,
        temperature=temperature,
        top_p=top_p,
        max_tokens=max_tokens,
    )


def _zhipu_completion(model, messages, temperature, top_p, max_tokens):
    zhipuai_mod = _load_zhipuai()
    client = zhipuai_mod.ZhipuAI(api_key=settings.ZHIPU_API_KEY)
    return client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=temperature,
        top_p=top_p,
        max_tokens=max_tokens,
    )


def create_chat_completion(model, messages, temperature=0.8, top_p=0.9, max_tokens=100):
    """Create a chat completion response with a zhipu/openai-compatible shape."""
    global _provider

    errors = []

    if getattr(settings, "DEEPSEEK_API_KEY", None):
        try:
            response = _deepseek_completion(
                model=model,
                messages=messages,
                temperature=temperature,
                top_p=top_p,
                max_tokens=max_tokens,
            )
            _provider = "deepseek"
            return response
        except Exception as e:
            errors.append(f"deepseek: {e}")
            print(f"DeepSeek LLM call failed: {e}")

    if getattr(settings, "ZHIPU_API_KEY", None):
        try:
            response = _zhipu_completion(
                model=model,
                messages=messages,
                temperature=temperature,
                top_p=top_p,
                max_tokens=max_tokens,
            )
            _provider = "zhipuai"
            return response
        except Exception as e:
            errors.append(f"zhipuai: {e}")
            print(f"ZhipuAI LLM call failed: {e}")

    _provider = None
    detail = "; ".join(errors) if errors else "no configured provider"
    raise RuntimeError(f"No available LLM provider. {detail}")
