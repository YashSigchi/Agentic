from pathlib import Path
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from utils.config import Config
from utils.logger import get_logger
logger = get_logger(__name__)
def load_and_split_documents():
    kb_dir = Config.KNOWLEDGE_BASE_DIR
    if not kb_dir.exists():
        logger.warning("Knowledge base directory does not exist: %s", kb_dir)
        return []
    documents = []
    for txt_file in sorted(kb_dir.glob("*.txt")):
        try:
            loader = TextLoader(str(txt_file), encoding="utf-8")
            documents.extend(loader.load())
            logger.info("Loaded document: %s", txt_file.name)
        except Exception as exc:
            logger.error("Failed to load %s: %s", txt_file.name, exc)
    if not documents:
        logger.warning("No .txt documents found in %s", kb_dir)
        return []
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50,
        length_function=len,
    )
    chunks = splitter.split_documents(documents)
    logger.info("Split %d documents into %d chunks.", len(documents), len(chunks))
    return chunks