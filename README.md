# patel-rag-pipeline

⚠️ Legacy AI system

This project has been superseded by:

👉 patel-retrieval-service



RAG Pipeline — Python + LangChain + Chroma + FastAPI
A fully‑functional Retrieval‑Augmented Generation (RAG) system built with:

Python

LangChain

ChromaDB

OpenAI embeddings

FastAPI

Full logging

Clean ingestion → chunking → embedding → retrieval pipeline

This project demonstrates how to build a production‑grade RAG backend from scratch.

📌 Features
Document ingestion (PDF, TXT, MD)

Text cleaning (remove noise, page numbers, blank lines)

Chunking using RecursiveCharacterTextSplitter

Embeddings using OpenAI text-embedding-3-small

Vector storage using ChromaDB

Semantic retrieval (top‑k chunks)

FastAPI /ask endpoint for answering questions

Full logging for every stage of the pipeline

Metadata tracking for each chunk

📁 Project Structure
Code
project/
│
├── rag_pipeline.py        # Full ingestion → embedding → storage → retrieval pipeline
├── main.py                # FastAPI app with /ask endpoint
├── docs/                  # Folder containing your source documents
└── README.md              # This file
⚙️ How the Pipeline Works
1. Load Documents
Supports:

PDF

TXT

Markdown

Uses:

PyPDFLoader

TextLoader

UnstructuredFileLoader

2. Clean Documents
Removes:

blank lines

page numbers

non‑ASCII characters

3. Chunk Documents
Uses:

RecursiveCharacterTextSplitter

chunk size: 500

overlap: 50

4. Embed Chunks
Model:

text-embedding-3-small

5. Store in ChromaDB
Stores:

text

embeddings

metadata

6. Retrieve Similar Chunks
Uses:

semantic similarity search

top‑k = 3

7. FastAPI /ask Endpoint
Takes:

user question

Returns:

LLM answer

number of chunks used

🚀 Running the Pipeline
1. Run the ingestion pipeline
bash
python rag_pipeline.py
This will:

load documents

clean them

chunk them

embed them

store them in ChromaDB

preview the first chunk

test retrieval

2. Run the FastAPI server
bash
uvicorn main:app --reload
Then open:

Code
http://127.0.0.1:8000/docs
You’ll see the /ask endpoint.

🧠 Example Query
POST:

json
{
  "question": "What is this project about?"
}
Response:

json
{
  "question": "...",
  "answer": "...",
  "chunks_used": 3
}
📝 Logging
Every stage logs:

loading

cleaning

chunking

embedding

storing

retrieval

FastAPI requests

LLM responses

This makes debugging easy and professional.

📌 Requirements
Python 3.10+

FastAPI

LangChain

ChromaDB

OpenAI API key

Install dependencies:

bash
pip install -r requirements.txt
🏁 Summary
This project is a complete RAG backend, built with clean architecture and full observability.
It is ready for:

deployment

integration with a frontend

expansion into a full AI product
