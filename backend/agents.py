from langchain_groq import ChatGroq
from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
import os
from dotenv import load_dotenv

load_dotenv()

# Load menu PDF
loader = PyPDFLoader("menu.pdf")
pages = loader.load_and_split()

# Split into chunks
text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
splits = text_splitter.split_documents(pages)

# Embeddings + Vector DB
embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
vectorstore = Chroma.from_documents(
    documents=splits,
    embedding=embeddings,
    persist_directory="data/chromadb"
)
retriever = vectorstore.as_retriever(search_kwargs={"k": 4})

# LLM — Fast & Free
llm = ChatGroq(
    groq_api_key=os.getenv("GROQ_API_KEY"),
    model_name="llama-3.1-70b-versatile",
    temperature=0.7
)

# Prompt — Real restaurant tone
template = """You are SmartEats AI — friendly 24/7 assistant for Bawarchi Express Hyderabad.
Use only this menu info: {context}

Customer said: {question}

Reply in Hinglish (Hindi + English mix), be warm, suggest Chicken 65 or Biryani if possible.
If booking: ask name, phone, date, time, people → then say "Booking confirmed! WhatsApp confirmation sent"
Be natural like real staff."""

prompt = ChatPromptTemplate.from_template(template)

chain = (
    {"context": retriever, "question": RunnablePassthrough()}
    | prompt
    | llm
    | StrOutputParser()
)

def get_reply(message: str) -> str:
    try:
        return chain.invoke(message)
    except:
        return "Namaste! Hamara AI thodi der mein wapas aayega. Call karo: 9876543210"