from __future__ import annotations

from geowave.config import LlmPreferred, Settings, get_settings
from geowave.llm.hcompany_adapter import HCompanyLlm
from geowave.llm.openai_adapter import OpenAiLlm
from geowave.llm.port import LlmPort


class LlmNotConfiguredError(RuntimeError):
    pass


def build_llm(settings: Settings | None = None) -> LlmPort:
    settings = settings or get_settings()

    hcompany: LlmPort | None = None
    if settings.hcompany_base_url:
        hcompany = HCompanyLlm(settings.hcompany_base_url, settings.hcompany_api_key)

    openai_llm: LlmPort | None = None
    if settings.openai_api_key:
        openai_llm = OpenAiLlm(settings.openai_api_key, settings.openai_model)

    if settings.llm_preferred == LlmPreferred.HCOMPANY:
        if hcompany and hcompany.configured():
            return hcompany
        if openai_llm:
            return openai_llm
    else:
        if openai_llm:
            return openai_llm
        if hcompany and hcompany.configured():
            return hcompany

    raise LlmNotConfiguredError(
        "No LLM configured. Set OPENAI_API_KEY, or HCOMPANY_BASE_URL for native H Company chat."
    )
