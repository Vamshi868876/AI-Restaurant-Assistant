from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from twilio.twiml.messaging_response import MessagingResponse
from langchain_groq import ChatGroq
from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from dotenv import load_dotenv
import os

load_dotenv()

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

# Load menu + build vector DB
loader = PyPDFLoader("menu.pdf")
docs = loader.load()
splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
texts = splitter.split_documents(docs)
embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
vectorstore = Chroma.from_documents(texts, embeddings, persist_directory="chroma_db")
retriever = vectorstore.as_retriever()

# LLM
llm = ChatGroq(groq_api_key=os.getenv("GROQ_API_KEY"), model_name="llama-3.1-70b-versatile", temperature=0.7)

# Prompt
template = """You are SmartEats AI, a friendly 24/7 assistant for Bawarchi Express restaurant.
Use only this menu info: {context}

Customer: {question}
Reply in simple Hinglish. Be warm, polite, suggest specials, ask for booking details."""
prompt = PromptTemplate.from_template(template)

chain = (
    {"context": retriever, "question": RunnablePassthrough()}
    | prompt
    | llm
    | StrOutputParser()
)

def get_ai_reply(message: str) -> str:
    try:
        return chain.invoke(message)
    except:
        return "Namaste! AI busy hai, call karo 9876543210"

# Web chat
@app.post("/chat")
async def chat(request: Request):
    data = await request.json()
    reply = get_ai_reply(data.get("message", ""))
    return {"reply": reply}

# WhatsApp webhook
@app.post("/whatsapp")
async def whatsapp(request: Request):
    form = await request.form()
    incoming = form.get("Body", "").strip()
    reply = get_ai_reply(incoming)
    resp = MessagingResponse()
    resp.message(reply)
    return HTMLResponse(content=str(resp), media_type="application/xml")

@app.get("/")
def home():
    return {"message": "SmartEats AI is LIVE 24/7!"}