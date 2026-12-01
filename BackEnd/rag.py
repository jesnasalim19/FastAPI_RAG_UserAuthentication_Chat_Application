import os
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import (
RecursiveCharacterTextSplitter
)
from langchain_community.vectorstores import FAISS
from langchain_google_genai import (
ChatGoogleGenerativeAI, 
GoogleGenerativeAIEmbeddings
)

load_dotenv()

API_KEY = os.getenv('GEMINI_API_KEY')

MODEL_NAME = os.getenv('MODEL_NAME',"gemini-2.5-flash")

EMBEDDING_MODEL = os.getenv('EMBEDDING_MODEL')

vectorstore = None

def create_vector_store(file_path):
    global vectorstore
    loader = PyPDFLoader(file_path)
    documents = loader.load()
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size = 1000,
        chunk_overlap = 200
    )
    chunks = text_splitter.split_documents(
        documents
    )
    embeddings = GoogleGenerativeAIEmbeddings(
        model = EMBEDDING_MODEL
    )
    vectorstore = FAISS.from_documents(
        chunks,embeddings
    )
    return len(chunks)


def ask_question(question):
    global vectorstore
    if vectorstore is None:
        raise ValueError("Please upload document first")
    retriever = vectorstore.as_retriever(
        search_kwargs={"k": 3}
    )
    documents = retriever.invoke(question)
    context = "\n\n".join(
        d.page_content
        for d in documents
    )
    llm = ChatGoogleGenerativeAI(
        model = MODEL_NAME
    )
    prompt = f""" 
    You are a helpful document assistant. 
    Answer the question using only the provided document context. 
    If the answer cannot be found in the context, 
    say: "I could not find the answer in the document." 
    Context:
    {context}
    Question:
    {question}
    Answer: """
    response = llm.invoke(prompt)
    return response.content
       

    