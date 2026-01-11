"""LLM 适配器：优先使用 Deepseek（若可用），否则回退到 zhipuai。

提供统一的 `create_chat_completion` 接口以保持现有调用逻辑不变。
"""

from django.conf import settings

_provider = None
_deepseek = None
_zhipuai = None


def _init_provider():
    global _provider, _deepseek, _zhipuai
    if _provider is not None:
        return
    import importlib

    try:
        _deepseek = importlib.import_module("deepseek")
        _provider = "deepseek"
        print("LLM adapter: using deepseek")
        return
    except Exception as e:
        print("LLM adapter: deepseek import failed:", e)

    try:
        _zhipuai = importlib.import_module("zhipuai")
        _provider = "zhipuai"
        print("LLM adapter: using zhipuai")
        return
    except Exception as e:
        print("LLM adapter: zhipuai import failed:", e)
        _provider = None


def create_chat_completion(model, messages, temperature=0.8, top_p=0.9, max_tokens=100):
    """创建聊天完成请求。

    返回的 response 保持与原始 SDK 相似的结构，调用方可继续使用
    `response.choices[0].message.content` 等字段以兼容现有代码。
    """
    _init_provider()

    if _provider == "deepseek":
        try:
            # Deepseek 新版接口：deepseek.api.DeepSeekAPI
            api_mod = getattr(_deepseek, "api", None)
            if api_mod and hasattr(api_mod, "DeepSeekAPI"):
                api_client = api_mod.DeepSeekAPI(
                    api_key=getattr(settings, "DEEPSEEK_API_KEY", None)
                )

                # deepseek 的 chat_completion 接口接受 messages 列表或字符串
                # deepseek 的可用模型与原来不同，尝试选择合适的模型名称
                try:
                    available = api_client.get_models()
                except Exception:
                    available = []

                chosen_model = model
                if model not in available:
                    # 如果原模型是 glm-4 或类似，回退到 deepseek-chat
                    if "glm" in str(model).lower() or not available:
                        chosen_model = "deepseek-chat"
                    else:
                        chosen_model = available[0]

                print("Deepseek chosen model:", chosen_model)
                content = api_client.chat_completion(
                    prompt=messages,
                    stream=False,
                    model=chosen_model,
                    temperature=temperature,
                    top_p=top_p,
                    max_tokens=max_tokens,
                )
                print("Deepseek chat_completion result type:", type(content))

                # 构造兼容 zhipuai 的返回对象
                import types

                resp = types.SimpleNamespace()
                resp.choices = [
                    types.SimpleNamespace(
                        message=types.SimpleNamespace(content=content)
                    )
                ]
                return resp
        except Exception:
            import traceback

            print("Deepseek chat_completion exception:\n", traceback.format_exc())
            pass
        except Exception:
            # 如果 deepseek 调用失败，降级到 zhipuai（若可用）
            pass

    if _provider == "zhipuai":
        client = _zhipuai.ZhipuAI(api_key=getattr(settings, "ZHIPU_API_KEY", None))
        return client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=temperature,
            top_p=top_p,
            max_tokens=max_tokens,
        )

    raise RuntimeError(
        "没有可用的 LLM 提供者：请安装 deepseek 或 zhipuai，并在设置中配置对应的 API key。"
    )
