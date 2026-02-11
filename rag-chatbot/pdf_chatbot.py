import os
import streamlit as st
import google.generativeai as genai

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings

st.title("PDF Q&A (Gemini Native RAG)")

key = os.getenv("GOOGLE_API_KEY")

if not key:
    st.error("API key missing")
    st.stop()

genai.configure(api_key=key)
model = genai.GenerativeModel("models/gemini-2.5-flash")

# Load PDF
loader = PyPDFLoader("AWS_Guide.pdf")
docs = loader.load()

splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=200
)
chunks = splitter.split_documents(docs)

embeddings = HuggingFaceEmbeddings(
    model_name="all-MiniLM-L6-v2"
)

db = FAISS.from_documents(chunks, embeddings)
retriever = db.as_retriever()

query = st.text_input("Ask a question:")

if query:
    context_docs = retriever.invoke(query)
    context = "\n\n".join([d.page_content for d in context_docs])

    prompt = f"""
Answer based only on this context:

{context}

Question: {query}
"""

    response = model.generate_content(prompt)
    st.write(response.text)
