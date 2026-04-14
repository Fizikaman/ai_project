import logging
from pathlib import Path

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_ollama import OllamaEmbeddings
from langchain_text_splitters import MarkdownTextSplitter

from settings.config import settings

_retriever = None
logger = logging.getLogger("agent")


def _load_markdown_with_fallback(md_file: Path):
    raw = md_file.read_bytes()
    for encoding in ("utf-8", "utf-8-sig", "utf-16", "utf-16-le", "utf-16-be", "cp1251"):
        try:
            text = raw.decode(encoding)
            if "\x00" in text:
                continue
            return [Document(page_content=text, metadata={"source": str(md_file)})]
        except UnicodeDecodeError:
            continue
    text = raw.decode("utf-8", errors="ignore").replace("\x00", "")
    if not text.strip():
        raise ValueError(f"Failed to decode non-empty text from {md_file}")
    return [Document(page_content=text, metadata={"source": str(md_file)})]


def get_retriever():
    global _retriever
    if _retriever is not None:
        return _retriever

    docs_dir = Path(settings.docs_dir)
    documents = []
    failed_files = []

    for md_file in docs_dir.glob("*.md"):
        try:
            documents.extend(_load_markdown_with_fallback(md_file))
        except Exception as exc:
            failed_files.append(md_file.name)
            logger.error("Failed to load markdown file", extra={"file": str(md_file), "error": str(exc)})

    if not documents:
        if failed_files:
            raise FileNotFoundError(f"No readable .md files in {docs_dir}. Failed: {', '.join(failed_files)}")
        raise FileNotFoundError(f"No .md files found in {docs_dir}")

    splitter = MarkdownTextSplitter(chunk_size=300, chunk_overlap=50)
    chunks = splitter.split_documents(documents)
    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=OllamaEmbeddings(
            model=settings.ollama_embedding_model,
            base_url=settings.ollama_base_url,
        ),
    )
    _retriever = vectorstore.as_retriever(search_kwargs={"k": 2})
    return _retriever
