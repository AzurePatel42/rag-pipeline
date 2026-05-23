import os
import re
import logging

# ---------------------------------------------------------
# GLOBAL LOGGING CONFIG
# ---------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


from langchain_community.document_loaders import (
    PyPDFLoader,
    TextLoader,
    UnstructuredFileLoader,
)

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma


# ---------------------------------------------------------
# 1. LOAD DOCUMENTS
# ---------------------------------------------------------
def load_documents(folder_path: str):
    logger.info(f"Loading documents from folder: {folder_path}")
    documents = []

    for filename in os.listdir(folder_path):
        file_path = os.path.join(folder_path, filename)

        if filename.lower().endswith(".pdf"):
            loader = PyPDFLoader(file_path)
            documents.extend(loader.load())
            logger.info(f"Loaded PDF: {filename}")

        elif filename.lower().endswith(".txt"):
            loader = TextLoader(file_path, encoding="utf-8")
            documents.extend(loader.load())
            logger.info(f"Loaded TXT: {filename}")

        elif filename.lower().endswith(".md"):
            loader = UnstructuredFileLoader(file_path)
            documents.extend(loader.load())
            logger.info(f"Loaded MD: {filename}")

        else:
            logger.warning(f"Skipping unsupported file: {filename}")

    logger.info(f"Total documents loaded: {len(documents)}")
    return documents


# ---------------------------------------------------------
# 2. CLEAN TEXT
# ---------------------------------------------------------
def clean_text(text: str) -> str:
    text = re.sub(r"\n\s*\n", "\n", text)
    text = re.sub(r"Page\s*\d+|\d+/\d+", "", text)
    text = text.encode("ascii", "ignore").decode()
    return text.strip()


def clean_documents(documents):
    logger.info(f"Cleaning {len(documents)} documents")
    cleaned_docs = []

    for doc in documents:
        doc.page_content = clean_text(doc.page_content)
        cleaned_docs.append(doc)

    logger.info("Cleaning complete")
    return cleaned_docs


# ---------------------------------------------------------
# 3. CHUNK DOCUMENTS
# ---------------------------------------------------------
def chunk_documents(documents, chunk_size: int = 500, chunk_overlap: int = 50):
    logger.info(f"Chunking documents with size={chunk_size}, overlap={chunk_overlap}")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len,
    )

    chunks = splitter.split_documents(documents)
    logger.info(f"Created {len(chunks)} chunks")

    return chunks


# ---------------------------------------------------------
# 4. EMBEDDINGS
# ---------------------------------------------------------
def embed_documents(documents):
    logger.info(f"Embedding {len(documents)} chunks")

    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
    vectors = embeddings.embed_documents([doc.page_content for doc in documents])

    logger.info(f"Embedding complete. Vector dimension: {len(vectors[0])}")
    return vectors


# ---------------------------------------------------------
# 5. STORE IN CHROMA
# ---------------------------------------------------------
def store_vectors_in_chroma(documents, vectors):
    persist_dir = r"C:\azurepatel42_rag_project01\chroma_db"

    logger.info(f"Storing {len(documents)} vectors into Chroma at {persist_dir}")

    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")

    db = Chroma(
        collection_name="rag_collection",
        embedding_function=embeddings,
        persist_directory=persist_dir
    )

    for doc, vector in zip(documents, vectors):
        db.add_texts(
            texts=[doc.page_content],
            embeddings=[vector],
            metadatas=[doc.metadata]
        )
        logger.info(f"Stored chunk with metadata: {doc.metadata}")

    logger.info("ChromaDB storage complete")
    return db


    for doc, vector in zip(documents, vectors):
        db.add_texts(
            texts=[doc.page_content],
            embeddings=[vector],
            metadatas=[doc.metadata]
        )
        logger.info(f"Stored chunk with metadata: {doc.metadata}")

    logger.info("ChromaDB storage complete")
    return db



# ---------------------------------------------------------
# 6. RETRIEVAL
# ---------------------------------------------------------
def retrieve_similar_chunks(query: str, k: int = 3):
    logger.info(f"Retrieving top {k} chunks for query: {query}")

    persist_dir = r"C:\azurepatel42_rag_project01\chroma_db"

    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")

    db = Chroma(
        collection_name="rag_collection",
        embedding_function=embeddings,
        persist_directory=persist_dir
    )

    results = db.similarity_search(query, k=k)

    for i, doc in enumerate(results, start=1):
        logger.info(f"[Retrieved Chunk {i}] metadata={doc.metadata}")

    return results



# ---------------------------------------------------------
# MAIN EXECUTION
# ---------------------------------------------------------
if __name__ == "__main__":
    logger.info("Starting RAG pipeline...")

    docs = load_documents("docs")
    logger.info(f"Loaded {len(docs)} documents")

    cleaned_docs = clean_documents(docs)

    chunked_docs = chunk_documents(cleaned_docs)
    logger.info(f"Chunking complete: {len(chunked_docs)} chunks")

    vectors = embed_documents(chunked_docs)
    logger.info(f"Embedding complete: {len(vectors)} vectors")

    db = store_vectors_in_chroma(chunked_docs, vectors)

    logger.info("Previewing first chunk...")
    print("-" * 80)
    print(chunked_docs[0].page_content[:500])

    query = "What is this project about?"
    results = retrieve_similar_chunks(query)

    print("\nTop retrieved chunks:")
    print("-" * 80)
    for i, doc in enumerate(results, start=1):
        print(f"\n[Chunk {i}]")
        print(doc.page_content[:500])
