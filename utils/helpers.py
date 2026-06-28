import os
from utils.config import Config
from utils.logger import get_logger
logger = get_logger(__name__)
def get_llm(temperature: float = 0.0):
    Config.validate()
    provider = Config.LLM_PROVIDER
    model = Config.MODEL_NAME
    if provider == "groq":
        from langchain_groq import ChatGroq
        logger.info("Initializing Groq LLM (model=%s)", model)
        return ChatGroq(
            model=model,
            temperature=temperature,
            api_key=Config.GROQ_API_KEY,
        )
    if provider == "openai":
        from langchain_openai import ChatOpenAI
        logger.info("Initializing OpenAI LLM (model=%s)", model)
        return ChatOpenAI(
            model=model,
            temperature=temperature,
            api_key=Config.OPENAI_API_KEY,
        )
    if provider == "gemini":
        from langchain_google_genai import ChatGoogleGenerativeAI
        logger.info("Initializing Gemini LLM (model=%s)", model)
        if "GOOGLE_API_KEY" not in os.environ and Config.GEMINI_API_KEY:
            os.environ["GOOGLE_API_KEY"] = Config.GEMINI_API_KEY
        return ChatGoogleGenerativeAI(
            model=model,
            temperature=temperature,
            google_api_key=Config.GEMINI_API_KEY,
        )
    raise ValueError(
        f"Unsupported LLM_PROVIDER: '{provider}'. "
        "Choose from: groq, openai, gemini."
    )
def get_embeddings():
    Config.validate()
    provider = Config.LLM_PROVIDER
    if provider == "groq":
        from langchain_huggingface import HuggingFaceEmbeddings
        logger.info("Initializing HuggingFace Embeddings (for Groq provider)")
        return HuggingFaceEmbeddings(
            model_name="all-MiniLM-L6-v2",
        )
    if provider == "openai":
        from langchain_openai import OpenAIEmbeddings
        logger.info("Initializing OpenAI Embeddings")
        return OpenAIEmbeddings(api_key=Config.OPENAI_API_KEY)
    if provider == "gemini":
        import os as _os
        from langchain_google_genai import GoogleGenerativeAIEmbeddings
        logger.info("Initializing Google Generative AI Embeddings")
        if "GOOGLE_API_KEY" not in _os.environ and Config.GEMINI_API_KEY:
            _os.environ["GOOGLE_API_KEY"] = Config.GEMINI_API_KEY
        return GoogleGenerativeAIEmbeddings(
            model="models/text-embedding-004",
            google_api_key=Config.GEMINI_API_KEY,
        )
    raise ValueError(
        f"Unsupported LLM_PROVIDER for embeddings: '{provider}'."
    )