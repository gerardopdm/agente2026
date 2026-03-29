"""
Factory LangChain: dado un LLMConnection, instancia el Chat correcto (Fase 2).
"""
from langchain_core.language_models.chat_models import BaseChatModel

from .models import LLMConnection


def get_chat_model(connection: LLMConnection) -> BaseChatModel:
    """
    Construye el modelo de chat LangChain según el proveedor de la conexión.
    Usa API key descifrada y parámetros (modelo, temperatura, max_tokens, base_url si aplica).
    """
    api_key = connection.get_api_key()
    model_name = connection.default_model
    temperature = connection.temperature
    max_tokens = connection.max_tokens
    base_url = (connection.base_url or "").strip() or None

    provider = connection.provider

    if provider == "openai":
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(
            model=model_name,
            temperature=temperature,
            max_tokens=max_tokens,
            api_key=api_key or None,
            base_url=base_url,
        )

    if provider == "anthropic":
        from langchain_anthropic import ChatAnthropic
        return ChatAnthropic(
            model=model_name,
            temperature=temperature,
            max_tokens=max_tokens,
            api_key=api_key or None,
        )

    if provider == "google":
        from langchain_google_genai import ChatGoogleGenerativeAI
        return ChatGoogleGenerativeAI(
            model=model_name,
            temperature=temperature,
            max_output_tokens=max_tokens,
            google_api_key=api_key or None,
        )

    if provider == "groq":
        from langchain_groq import ChatGroq
        return ChatGroq(
            model=model_name,
            temperature=temperature,
            max_tokens=max_tokens,
            api_key=api_key or None,
        )

    if provider == "ollama":
        from langchain_ollama import ChatOllama
        # Ollama suele ir en localhost:11434; base_url es opcional
        # verify_ssl=False para servidores HTTPS con certificado autofirmado o CA interna
        client_kwargs = {}
        if getattr(connection, "verify_ssl", True) is False:
            client_kwargs["verify"] = False
        return ChatOllama(
            model=model_name,
            temperature=temperature,
            num_predict=max_tokens,
            base_url=base_url or "http://localhost:11434",
            client_kwargs=client_kwargs or None,
        )

    raise ValueError(f"Proveedor no soportado: {provider}")
