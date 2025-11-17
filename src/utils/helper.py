from langchain.document_loaders import PyPDFLoader, DirectoryLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.embeddings import HuggingFaceEmbeddings
from typing import List
from langchain.schema import Document
# from agno.memory.v2.db.postgres import PostgresMemoryDb
# from agno.memory.v2.memory import Memory
# from agno.storage.postgres import PostgresStorage 
from constants import *
from agno.models.google import Gemini
import psycopg2
from .llm_model import get_model
from os import getenv
from dotenv import load_dotenv
import os

from typing import Optional
import uuid
from datetime import datetime

users_db = {}
sessions_db = {}

def get_or_create_user(user_id: Optional[str]) -> str:

    if user_id and user_id in users_db:
        return user_id
    
    if user_id:
         return user_id
    
    # create new user
    new_user_id = str(uuid.uuid4())
    # users_db[new_user_id] = User(user_id=new_user_id)
    return new_user_id


def get_or_create_session(user_id: str, session_id: Optional[str]) -> str:
    if session_id and session_id in sessions_db:
        sessions_db[session_id].last_active = datetime.utcnow()
        return session_id
    if session_id:
         return session_id
    
    # create new session
    new_session_id = str(uuid.uuid4())
    # sessions_db[new_session_id] = Session(session_id=new_session_id, user_id=user_id)
    return new_session_id



load_dotenv()
MODEL_ID = os.getenv("MODEL_ID")
if not MODEL_ID:
        raise ValueError("Gemini environment variable is not set.")
MODEL_API_KEY = os.getenv("MODEL_API_KEY")
if not MODEL_API_KEY:
        raise ValueError("MODEL_API_KEY environment variable is not set.")

DEFAULT_MODEL_ID = "gemini-2.0-flash-exp"


#Extract Data From the PDF File
def load_pdf_file(data):
    loader= DirectoryLoader(data,
                            glob="*.pdf",
                            loader_cls=PyPDFLoader)

    documents=loader.load()

    return documents



def filter_to_minimal_docs(docs: List[Document]) -> List[Document]:
    """
    Given a list of Document objects, return a new list of Document objects
    containing only 'source' in metadata and the original page_content.
    """
    minimal_docs: List[Document] = []
    for doc in docs:
        src = doc.metadata.get("source")
        minimal_docs.append(
            Document(
                page_content=doc.page_content,
                metadata={"source": src}
            )
        )
    return minimal_docs



#Split the Data into Text Chunks
def text_split(extracted_data):
    text_splitter=RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=20)
    text_chunks=text_splitter.split_documents(extracted_data)
    return text_chunks



#Download the Embeddings from HuggingFace 
def download_hugging_face_embeddings():
    embeddings=HuggingFaceEmbeddings(model_name='sentence-transformers/all-MiniLM-L6-v2')  #this model return 384 dimensions
    return embeddings

# memory = Memory(
#     model=get_model(MODEL_ID,MODEL_API_KEY),
#     db = PostgresMemoryDb(table_name="querybot_user_memories", db_url=PG_CONNECTION, schema="public")
# )

# storage = PostgresStorage(table_name="querybot_agent_sessions", db_url=PG_CONNECTION, schema="public")

