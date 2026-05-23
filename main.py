from fastapi import FastAPI
from pydantic import BaseModel

from rag_pipeline import retrieve_similar_chunks
from langchain_openai import ChatOpenAI

app = FastAPI()


class AskRequest(BaseModel):
    question: str


@app.post("/ask")
async def ask_endpoint(payload: AskRequest):
    # 1. Get the user question
    question = payload.question

    # 2. Retrieve relevant chunks from Chroma
    retrieved_docs = retrieve_similar_chunks(question, k=3)

    # 3. Build context string from retrieved chunks
    context_parts = [doc.page_content for doc in retrieved_docs]
    context = "\n\n---\n\n".join(context_parts)

    # 4. Build the final prompt for the LLM
    prompt = f"""
You are a helpful assistant. Use ONLY the context below to answer the question.

CONTEXT:
{context}

QUESTION:
{question}

If the answer is not in the context, say "I don't know based on the provided documents."
"""

    # 5. Call the LLM
    llm = ChatOpenAI(model="gpt-4o-mini")
    response = llm.invoke(prompt)

    # 6. Return the answer as JSON
    return {
        "question": question,
        "answer": response.content,
        "chunks_used": len(retrieved_docs),
    }
