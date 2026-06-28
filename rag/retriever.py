from rag.vectorstore import get_vectorstore
from utils.logger import get_logger
logger = get_logger(__name__)
def retrieve_context(query: str, k: int = 3) -> str:
    vectorstore = get_vectorstore()
    if vectorstore is None:
        logger.warning("Vector store unavailable — returning empty context.")
        return ""
    retriever = vectorstore.as_retriever(search_kwargs={"k": k})
    docs = retriever.invoke(query)
    context = "\n\n".join(doc.page_content for doc in docs)
    logger.info("Retrieved %d document chunks for context.", len(docs))
    return context