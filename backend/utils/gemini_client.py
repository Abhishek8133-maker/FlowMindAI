"""Gemini LLM client utility using LangChain's GooglePalm (API key).

This helper constructs a LangChain `GooglePalm` chat model using an
API key from the `GEMINI_API_KEY` environment variable.
"""

import os
import sys
from typing import Optional

# DEBUG: snapshot at import time
print(
    "DEBUG import: os.environ GEMINI_MODEL =",
    repr(os.environ.get("GEMINI_MODEL")),
    file=sys.stderr,
)

try:
    from langchain.chat_models import GooglePalm  # type: ignore

    _HAS_GOOGLE_PALM = True
except Exception:
    _HAS_GOOGLE_PALM = False

from langchain.chat_models import init_chat_model  # noqa: E402


def create_llm(
    model_name: Optional[str] = None,
    temperature: Optional[float] = None,
    api_key: Optional[str] = None,
) -> object:
    # DEBUG: snapshot at function entry
    print(
        "DEBUG create_llm entry: os.environ GEMINI_MODEL =",
        repr(os.environ.get("GEMINI_MODEL")),
        file=sys.stderr,
    )
    gemini_key = api_key or os.getenv("GEMINI_API_KEY")
    gemini_model = model_name or os.getenv("GEMINI_MODEL", "gemini-3-flash-preview")

    if gemini_key:
        try:
            import google.genai as genai

            client = genai.Client(api_key=gemini_key)

            class _GenAIWrapper:
                def __init__(self, client, model, temperature=None):
                    self.client = client
                    self.model = model
                    self.temperature = temperature

                def invoke(self, prompt: str):
                    return self.client.models.generate_content(
                        model=self.model, contents=prompt
                    )

            print(
                f"DEBUG create_llm final: GEMINI_MODEL={gemini_model} GEMINI_KEY={'set' if bool(gemini_key) else 'unset'}",
                file=sys.stderr,
            )
            return _GenAIWrapper(client, gemini_model, temperature)
        except Exception:
            pass

    if not gemini_key:
        raise ValueError("GEMINI_API_KEY environment variable is required")

    # Provide both `model` and `model_name` to accommodate different provider
    # constructors / init helpers so the intended Gemini model is always used.
    kwargs = {"model": gemini_model, "model_name": gemini_model, "api_key": gemini_key}
    if temperature is not None:
        kwargs["temperature"] = temperature

    model_obj = None
    if _HAS_GOOGLE_PALM:
        model_obj = GooglePalm(**kwargs)

    try:
        # Prefer directly instantiating the LangChain google-genai chat model
        # implementation when available so we don't accidentally fall back to
        # an OpenAI provider implementation.
        from importlib import util

        if util.find_spec("langchain_google_genai"):
            try:
                from langchain_google_genai.chat_models import ChatGoogleGenerativeAI

                direct_kwargs = {"model": gemini_model, "api_key": gemini_key}
                if temperature is not None:
                    direct_kwargs["temperature"] = temperature
                model_obj = ChatGoogleGenerativeAI(**direct_kwargs)
            except Exception:
                # If direct class import/instantiation fails, fall back to
                # using init_chat_model with explicit model_provider.
                base_kwargs = {k: v for k, v in kwargs.items() if k not in ("model",)}
                model_obj = init_chat_model(
                    model_name=gemini_model,
                    model_provider="google_genai",
                    **base_kwargs,
                )
    except Exception:
        pass

    try:
        base_kwargs = {k: v for k, v in kwargs.items() if k not in ("model",)}
        if model_obj is None:
            model_obj = init_chat_model(
                model_name=gemini_model, model_provider="google_genai", **base_kwargs
            )
    except Exception as e:  # pragma: no cover - environment dependent
        raise ImportError(
            "Could not initialize Gemini model via LangChain. Install the appropriate "
            "provider integration (e.g. langchain-google-genai or langchain-google-vertexai) "
            "or use a compatible langchain. Original error: " + str(e)
        )

    try:
        if hasattr(model_obj, "invoke"):
            try:
                model_obj.invoke("Say hello")
            except Exception as e:
                msg = str(e)
                if "gpt-5-nano" in msg or "NOT_FOUND" in msg:
                    try:
                        import google.genai as genai

                        client = genai.Client(api_key=gemini_key)

                        class _DirectGenAI:
                            def __init__(self, client, model):
                                self.client = client
                                self.model = model

                            def invoke(self, prompt):
                                return self.client.models.generate_content(
                                    model=self.model, contents=prompt
                                )

                        return _DirectGenAI(client, gemini_model)
                    except Exception:
                        raise
                else:
                    raise
    except Exception:
        raise

    return model_obj
