from langchain_community.vectorstores import FAISS
from rag.loader import load_and_split_documents
from utils.helpers import get_embeddings
from utils.logger import get_logger
logger = get_logger(__name__)
_VECTORSTORE = None
def get_vectorstore():
    global _VECTORSTORE
    if _VECTORSTORE is not None:
        return _VECTORSTORE
    logger.info("Building FAISS vector store from knowledge base...")
    chunks = load_and_split_documents()
    if not chunks:
        logger.warning("No document chunks available — vector store not created.")
        return None
    embeddings = get_embeddings()
    _VECTORSTORE = FAISS.from_documents(chunks, embeddings)
    logger.info("FAISS vector store built successfully with %d chunks.", len(chunks))
    return _VECTORSTORE
def rebuild_vectorstore():
    global _VECTORSTORE
    _VECTORSTORE = None
    logger.info("Vector store cache cleared — will rebuild on next access.")
    return get_vectorstore()